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
from unittest import TestSuite, defaultTestLoader

TESTS_DIR = Path(__file__).resolve().parent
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


def run_group(names: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-B", "-m", "unittest", "-q", *names],
        cwd=TESTS_DIR,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        check=False,
    )


def main() -> int:
    names = test_names(defaultTestLoader.discover(str(TESTS_DIR)))
    if defaultTestLoader.errors:
        print("\n".join(defaultTestLoader.errors), file=sys.stderr)
        return 1
    if not names:
        print("No tests were found", file=sys.stderr)
        return 1

    # Leave one core free so the computer stays usable.
    workers = max(1, (os.cpu_count() or 2) - 1)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(run_group, group_tests(names)))

    failures = [result.stdout for result in results if result.returncode != 0]
    print("\n".join(failures) if failures else f"OK       All {len(names)} tests")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
