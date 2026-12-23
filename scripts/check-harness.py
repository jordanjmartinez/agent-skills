"""Check this development repository before a commit.

Read-only. Exits 0 when everything is in order, 1 when something needs
attention, and 2 when this Mac is not set up for editing.

This does not look at the installed hosts, which stay on the published version
until you run ~/.agents/update.sh. To check those, run:

  python3 ~/.agents/scripts/install.py check
"""

import re
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
# The other scripts need packages that are installed only in this environment.
HARNESS_PYTHON = ROOT / ".venv" / "bin" / "python"
PYTHON = HARNESS_PYTHON if HARNESS_PYTHON.exists() else Path(sys.executable)
SETUP_HELP = (
    "This copy is not set up for editing. It needs Python 3.11 or newer and two\n"
    'packages. Follow "Edit on another Mac" in README.md, in a development\n'
    "repository and not in ~/.agents."
)


def ready_for_editing() -> bool:
    """Return whether the chosen Python has what the other scripts import."""
    result = subprocess.run(
        [str(PYTHON), "-c", "import tomllib, yaml, markdown_it"],
        capture_output=True,
        check=False,
    )
    return result.returncode == 0


def run_script(name: str, *arguments: str) -> list[str]:
    """Run a harness script and return its output lines if it reports a problem."""
    result = subprocess.run(
        [str(PYTHON), "-B", str(ROOT / "scripts" / name), *arguments],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode == 0:
        return []
    return [line for line in (result.stdout + result.stderr).splitlines() if line]


def check_invocation_settings() -> list[str]:
    """A manual skill must be manual in every host, not only in some."""
    problems: list[str] = []
    for skill_dir in sorted(entry for entry in SKILLS_DIR.iterdir() if entry.is_dir()):
        skill_text = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
        frontmatter = skill_text.split("\n---", maxsplit=1)[0]
        codex_file = skill_dir / "agents" / "openai.yaml"
        codex_text = codex_file.read_text(encoding="utf-8") if codex_file.exists() else ""

        manual = re.search(r"^disable-model-invocation: *true", frontmatter, re.M)
        codex_manual = re.search(r"allow_implicit_invocation: *false", codex_text)
        if bool(manual) != bool(codex_manual):
            problems.append(
                f"{skill_dir.name}: SKILL.md and agents/openai.yaml disagree on manual use"
            )
    return problems


def main() -> int:
    if not ready_for_editing():
        print(SETUP_HELP, file=sys.stderr)
        return 2

    checks = {
        "Skill files and links": lambda: run_script(
            "validate-harness.py", "--skills-dir", str(SKILLS_DIR)
        ),
        "Built files": lambda: run_script("build.py", "--check"),
        "Manual and automatic settings": check_invocation_settings,
    }
    failed = False
    for title, check in checks.items():
        problems = check()
        failed = failed or bool(problems)
        print(f"{'PROBLEM' if problems else 'OK':<8} {title}")
        for problem in problems:
            print(f"         - {problem}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
