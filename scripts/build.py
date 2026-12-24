"""Build the files that each host reads, from the sources in this repository.

`built/<host>/` mirrors the host's own folder. For example,
`built/claude/CLAUDE.md` is installed as `~/.claude/CLAUDE.md`. This script
writes only inside `built/`. The installer copies those files to the hosts.

Needs Python 3.11 or newer.
"""

import argparse
import json
import sys
import tomllib
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
BUILT_DIR = ROOT / "built"
INSTRUCTION_FILES = {
    "claude": "CLAUDE.md",
    "codex": "AGENTS.md",
    "copilot": "copilot-instructions.md",
}
AGENT_SUFFIXES = {"claude": ".md", "codex": ".toml", "copilot": ".agent.md"}
AGENT_FIELDS = {"name", "description", "developer_instructions"}
NOTE = (
    "<!-- Generated file. To change it, edit instructions/ in the agent-skills "
    'development repository and follow "Make a change" in its README. -->\n\n'
)


def build_instructions(host: str) -> str:
    """Join the shared rules with the host's own section, if it has one."""
    sources = [ROOT / "instructions" / "shared.md"]
    # Not "claude.md": macOS ignores letter case, so Claude Code would load it as CLAUDE.md.
    host_source = ROOT / "instructions" / f"{host}-only.md"
    if host_source.exists():
        sources.append(host_source)

    sections = []
    for source in sources:
        section = source.read_text(encoding="utf-8").strip("\n")
        if not section.strip():
            raise ValueError(f"{source} is empty")
        sections.append(section)
    return NOTE + "\n\n".join(sections) + "\n"


def read_agent(agent_dir: Path) -> tuple[dict[str, str], str]:
    """Return the agent's shared fields and its instructions."""
    source = (agent_dir / "AGENT.md").read_text(encoding="utf-8")
    parts = source.split("+++\n", maxsplit=2)
    if len(parts) != 3 or parts[0] or not parts[2].strip():
        raise ValueError("expected TOML frontmatter followed by agent instructions")
    fields = tomllib.loads(parts[1])
    if fields.keys() != {"name", "description"} or fields["name"] != agent_dir.name:
        raise ValueError("frontmatter must define the matching name and a description")
    description = fields["description"]
    if not isinstance(description, str) or not description.strip():
        raise ValueError("the description must be a nonempty string")
    return fields, parts[2]


def build_codex_agent(agent_dir: Path) -> str:
    fields, instructions = read_agent(agent_dir)
    settings_file = agent_dir / "codex.toml"
    settings = settings_file.read_text(encoding="utf-8") if settings_file.exists() else ""
    settings_fields = tomllib.loads(settings)
    if settings_fields.keys() & AGENT_FIELDS:
        raise ValueError("codex.toml repeats a shared field")

    body = instructions.replace("\\", "\\\\").replace('"', '\\"')
    native = (
        f"name = {json.dumps(fields['name'], ensure_ascii=False)}\n"
        f"description = {json.dumps(fields['description'], ensure_ascii=False)}\n\n"
        f'developer_instructions = """\n{body}"""\n'
    )
    if settings.strip():
        native += f"\n{settings}"

    # Escaping mistakes would silently change the instructions, so read them back.
    expected = {**fields, "developer_instructions": instructions, **settings_fields}
    if tomllib.loads(native) != expected:
        raise ValueError("the generated TOML changes the instructions or settings")
    return native


def build_markdown_agent(agent_dir: Path, host: str) -> str:
    fields, instructions = read_agent(agent_dir)
    settings = json.loads((agent_dir / f"{host}.json").read_text(encoding="utf-8"))
    if not isinstance(settings, dict) or settings.keys() & AGENT_FIELDS:
        raise ValueError(f"{host}.json must be an object with no shared fields")
    metadata = "\n".join(
        f"{json.dumps(key)}: {json.dumps(value, ensure_ascii=False)}"
        for key, value in (fields | settings).items()
    )
    return f"---\n{metadata}\n---\n\n{instructions}"


def build_all() -> dict[Path, bytes]:
    """Return every built file's path and content."""
    built: dict[Path, bytes] = {}
    for host, file_name in INSTRUCTION_FILES.items():
        built[BUILT_DIR / host / file_name] = build_instructions(host).encode("utf-8")

    agent_dirs = sorted(entry for entry in (ROOT / "agents").iterdir() if entry.is_dir())
    for agent_dir in agent_dirs:
        for host, suffix in AGENT_SUFFIXES.items():
            try:
                if host == "codex":
                    native = build_codex_agent(agent_dir)
                else:
                    native = build_markdown_agent(agent_dir, host)
            except (OSError, ValueError) as error:
                raise ValueError(f"Agent {agent_dir.name!r} for {host}: {error}") from error
            path = BUILT_DIR / host / "agents" / f"{agent_dir.name}{suffix}"
            built[path] = native.encode("utf-8")
    return built


def existing_files() -> set[Path]:
    return {path for path in BUILT_DIR.rglob("*") if path.is_file()}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check", action="store_true", help="Report outdated files without writing"
    )
    args = parser.parse_args()

    try:
        built = build_all()
        changed = [
            path
            for path, content in built.items()
            if not path.is_file() or path.read_bytes() != content
        ]
        retired = sorted(existing_files() - built.keys())
        if args.check:
            for path in changed + retired:
                print(f"Out of date: {path.relative_to(ROOT)}")
            return 1 if changed or retired else 0

        for path in changed:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(built[path])
            print(f"Built {path.relative_to(ROOT)}")
        for path in retired:
            path.unlink()
            print(f"Removed {path.relative_to(ROOT)}")
        if not changed and not retired:
            print("Everything is up to date")
        return 0
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
