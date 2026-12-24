"""Validate the structure of the shared AI harness."""

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

import yaml
from markdown_it import MarkdownIt
from markdown_it.rules_inline import StateInline, link
from markdown_it.token import Token


MARKDOWN_SUFFIXES = {".md", ".markdown"}
RESOURCE_DIRECTORIES = {"agents", "assets", "scripts"}
HTML_ANCHOR = re.compile(r"""<a\s+(?:id|name)=["']([^"']+)["']""")


def link_with_line(state: StateInline, silent: bool) -> bool:
    """Record each parsed link's line offset within its inline block."""
    position = state.pos
    first_token = len(state.tokens)
    matched = link(state, silent)
    if matched and not silent:
        for token in state.tokens[first_token:]:
            if token.type == "link_open":
                token.meta["line_offset"] = state.src.count("\n", 0, position)
                break
    return matched


MARKDOWN = MarkdownIt("commonmark").enable("table")
MARKDOWN.inline.ruler.at("link", link_with_line)


def discover_skill_dirs(skills_dir: Path) -> list[Path]:
    """Return the immediate skill directories in name order."""
    return sorted(entry for entry in skills_dir.iterdir() if entry.is_dir())


def split_skill(source: str) -> tuple[str, str]:
    """Separate YAML from Markdown while preserving Markdown line numbers."""
    lines = source.split("\n")
    if lines[0].rstrip(" \t") != "---":
        raise ValueError("Missing opening YAML frontmatter delimiter (---)")

    for index, line in enumerate(lines[1:], start=1):
        if line.rstrip(" \t") == "---":
            frontmatter = "\n".join(lines[1:index]) + "\n"
            body = "\n" * (index + 1) + "\n".join(lines[index + 1 :])
            return frontmatter, body

    raise ValueError("Missing closing YAML frontmatter delimiter (---)")


def parse_yaml(source: str, description: str) -> object:
    """Parse YAML, raising ValueError for anything that cannot be read."""
    try:
        return yaml.safe_load(source)
    # PyYAML's scalar constructors can also raise built-in exceptions.
    except (
        yaml.YAMLError,
        LookupError,
        ValueError,
        OverflowError,
        RecursionError,
    ) as error:
        raise ValueError(f"Invalid YAML {description}") from error


def read_skill(skill_file: Path) -> tuple[object, str]:
    """Read an entrypoint's YAML frontmatter and Markdown body."""
    if not skill_file.is_file():
        raise ValueError("Expected a SKILL.md file")

    frontmatter, body = split_skill(skill_file.read_text(encoding="utf-8"))
    return parse_yaml(frontmatter, "frontmatter"), body


def validate_fields(frontmatter: object, directory_name: str) -> list[str]:
    """Return errors for the required skill fields."""
    if not isinstance(frontmatter, dict):
        return ["YAML frontmatter must be a mapping"]

    errors: list[str] = []
    for field in ("name", "description"):
        value = frontmatter.get(field)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{field!r} must be a nonblank string")
        elif field == "name" and value != directory_name:
            errors.append(
                f"'name' must match directory name {directory_name!r} "
                f"(found {value!r})"
            )

    return errors


def is_manual_in_codex(codex_file: Path) -> bool:
    """Return whether Codex uses a skill only when the user names it.

    Codex may also use a skill on its own unless this file turns that off.
    """
    if not codex_file.exists():
        return False
    settings = parse_yaml(codex_file.read_text(encoding="utf-8"), "settings")
    policy = settings.get("policy") if isinstance(settings, dict) else None
    return isinstance(policy, dict) and policy.get("allow_implicit_invocation") is False


def validate_invocation(frontmatter: object, skill_dir: Path) -> list[str]:
    """A manual skill must be manual in every host, not only in some."""
    if not isinstance(frontmatter, dict):
        return []  # validate_fields reports this.

    codex_file = skill_dir / "agents" / "openai.yaml"
    try:
        codex_manual = is_manual_in_codex(codex_file)
    except (OSError, ValueError) as error:
        return [f"{codex_file}: {error}"]

    manual = frontmatter.get("disable-model-invocation") is True
    if manual != codex_manual:
        return [f"{skill_dir}: SKILL.md and agents/openai.yaml disagree on manual use"]
    return []


def heading_anchors(tokens: list[Token]) -> set[str]:
    """Return generated heading anchors, including numbered duplicates."""
    anchors: set[str] = set()
    for index, token in enumerate(tokens):
        if token.type != "heading_open":
            continue
        children = tokens[index + 1].children or []
        text = "".join(
            child.content
            for child in children
            if child.type in {"text", "code_inline", "image"}
        )
        slug = re.sub(r"[^\w -]", "", text.lower()).replace(" ", "-")
        anchor = slug
        suffix = 1
        while anchor in anchors:
            anchor = f"{slug}-{suffix}"
            suffix += 1
        anchors.add(anchor)
    return anchors


def html_anchors(tokens: list[Token]) -> set[str]:
    """Return anchors written as <a id="..."> or <a name="...">."""
    anchors: set[str] = set()
    for token in tokens:
        for part in [token, *(token.children or [])]:
            if part.type in {"html_block", "html_inline"}:
                anchors.update(HTML_ANCHOR.findall(part.content))
    return anchors


def validate_target(source: Path, destination: str, tokens: list[Token]) -> str | None:
    """Resolve a local link and return the reason if it is invalid."""
    try:
        url = urlsplit(destination)
    except ValueError:
        return "invalid link destination"
    if url.scheme or url.netloc or destination.startswith("//"):
        return None

    path = source.parent / unquote(url.path) if url.path else source
    try:
        target = path.resolve(strict=True)
    except FileNotFoundError:
        return "target does not exist"
    except (OSError, RuntimeError, ValueError) as error:
        return f"cannot resolve target: {error}"

    if not url.fragment:
        return None
    if not target.is_file() or target.suffix.lower() not in MARKDOWN_SUFFIXES:
        return "section anchor requires a Markdown file"

    try:
        if not url.path:
            target_tokens = tokens
        else:
            body = target.read_text(encoding="utf-8")
            if target.name == "SKILL.md":
                _, body = split_skill(body)
            target_tokens = MARKDOWN.parse(body)
    except (OSError, ValueError) as error:
        return f"cannot read target Markdown: {error}"

    anchors = heading_anchors(target_tokens) | html_anchors(target_tokens)
    if unquote(url.fragment) not in anchors:
        return "section anchor does not exist"
    return None


def validate_markdown(source: Path, body: str) -> list[str]:
    """Check rendered Markdown links, excluding code and literal examples."""
    errors: list[str] = []
    tokens = MARKDOWN.parse(body)
    for block in tokens:
        if block.type != "inline" or block.map is None:
            continue
        for token in block.children or []:
            if token.type != "link_open":
                continue
            destination = token.attrGet("href")
            if not isinstance(destination, str):
                continue
            reason = validate_target(source, destination, tokens)
            if reason:
                line = block.map[0] + token.meta.get("line_offset", 0) + 1
                errors.append(f"{source}:{line}: {destination!r}: {reason}")
    return errors


def validate_companions(skill_dir: Path) -> list[str]:
    """Check companion placement and links, leaving runtime resources alone."""
    errors: list[str] = []
    for source in sorted(skill_dir.rglob("*")):
        relative = source.relative_to(skill_dir)
        if relative == Path("SKILL.md") or relative.parts[0] in RESOURCE_DIRECTORIES:
            continue
        if source.suffix.lower() not in MARKDOWN_SUFFIXES or not source.is_file():
            continue
        if relative.parts[0] != "references":
            errors.append(
                f"{source}:1: {relative.as_posix()!r}: companion must be under references/"
            )
        try:
            body = source.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as error:
            errors.append(
                f"{source}:1: {relative.as_posix()!r}: cannot read Markdown: {error}"
            )
        else:
            errors.extend(validate_markdown(source, body))
    return errors


def main() -> int:
    """Run the validator and return its exit status."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--skills-dir",
        type=Path,
        default=Path.home() / ".agents" / "skills",
        help="Skills directory to scan (default: ~/.agents/skills)",
    )
    args = parser.parse_args()

    try:
        skill_dirs = discover_skill_dirs(args.skills_dir)
    except OSError as error:
        message = f"Cannot scan {args.skills_dir}: {error.strerror}"
        print(message, file=sys.stderr)
        return 2

    errors: list[str] = []
    for skill_dir in skill_dirs:
        skill_file = skill_dir / "SKILL.md"
        try:
            frontmatter, body = read_skill(skill_file)
        except (OSError, ValueError) as error:
            errors.append(f"{skill_file}: {error}")
        else:
            for error in validate_fields(frontmatter, skill_dir.name):
                errors.append(f"{skill_file}: {error}")
            errors.extend(validate_invocation(frontmatter, skill_dir))
            errors.extend(validate_markdown(skill_file, body))
        errors.extend(validate_companions(skill_dir))

    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1

    count = len(skill_dirs)
    label = "directory" if count == 1 else "directories"
    print(f"Validated {count} skill {label} in {args.skills_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
