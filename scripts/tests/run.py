"""Run all tests in small groups, several groups at a time.

The installer tests start many small programs, so one after another they take
over a minute. Each test uses its own temporary folders, so they can overlap.
"""

import os
import subprocess
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest import TestLoader, TestSuite

ROOT = Path(__file__).resolve().parents[2]
TEST_FOLDERS = (ROOT / "scripts/tests", ROOT / "skills/code-tracing/tests")
GROUP_SIZE = 4


def test_names(suite: TestSuite) -> list[str]:
    names: list[str] = []
    for item in suite:
        names += test_names(item) if isinstance(item, TestSuite) else [item.id()]
    return names


def group_tests(names: list[str]) -> list[list[str]]:
    """Split each class into small groups, because a class shares its setup."""
    by_class: dict[str, list[str]] = defaultdict(list)
    for name in names:
        by_class[name.rpartition(".")[0]].append(name)
    return [
        tests[start : start + GROUP_SIZE]
        for tests in by_class.values()
        for start in range(0, len(tests), GROUP_SIZE)
    ]


def run_group(folder: Path, names: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-B", "-m", "unittest", "-q", *names],
        cwd=folder,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )


def main() -> int:
    folders: list[Path] = []
    groups: list[list[str]] = []
    for folder in TEST_FOLDERS:
        # Some Python versions keep using a loader's first folder, so make a new one.
        loader = TestLoader()
        names = test_names(loader.discover(str(folder)))
        if loader.errors:
            print("\n".join(loader.errors), file=sys.stderr)
            return 1
        if not names:
            print(f"No tests were found in {folder}", file=sys.stderr)
            return 1
        folder_groups = group_tests(names)
        groups += folder_groups
        folders += [folder] * len(folder_groups)

    # Leave one core free so the computer stays usable.
    workers = max(1, (os.cpu_count() or 2) - 1)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(run_group, folders, groups))

    failures = [result.stdout for result in results if result.returncode != 0]
    print("\n".join(failures) if failures else f"OK       All {sum(map(len, groups))} tests")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
