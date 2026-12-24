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
CASES_DIR = ROOT / "evals" / "cases"
REQUEST_SUFFIX = ".request.txt"
SHARED_LABEL = "all cases"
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


def read_expected_cases(expected_file: Path) -> set[str]:
    """Return the case that each line names, leaving out lines shared by all cases.

    A label can add a detail after the case name, such as "revise, voice:" or
    "revise (skill in effect: implement):". A line without a colon has no label,
    so the whole line is returned and gets reported as a case with no request.
    """
    if not expected_file.exists():
        return set()
    lines = expected_file.read_text(encoding="utf-8").splitlines()
    names: set[str] = set()
    for line in lines:
        if ":" in line:
            names.add(re.split(r",| \(|:", line)[0])
        elif line.strip():
            names.add(line)
    return names - {SHARED_LABEL}


def find_unpaired_cases() -> list[str]:
    """Return a problem for each saved case that is missing one of its two parts."""
    if not CASES_DIR.is_dir():
        return ["evals/cases is missing"]

    problems: list[str] = []
    for folder in sorted(path for path in CASES_DIR.iterdir() if path.is_dir()):
        requests = {
            path.name.removesuffix(REQUEST_SUFFIX)
            for path in folder.glob(f"*{REQUEST_SUFFIX}")
        }
        expected = read_expected_cases(folder / "expected.txt")
        for case in sorted(requests - expected):
            problems.append(f"{folder.name}/{case}: has a request but no expected result")
        for case in sorted(expected - requests):
            problems.append(f"{folder.name}/{case}: has an expected result but no request")
    return problems


def main() -> int:
    if not ready_for_editing():
        print(SETUP_HELP, file=sys.stderr)
        return 2

    checks = {
        "Skill files, links, and settings": lambda: run_script(
            "validate-harness.py", "--skills-dir", str(SKILLS_DIR)
        ),
        "Built files": lambda: run_script("build.py", "--check"),
        "Saved test cases": find_unpaired_cases,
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
