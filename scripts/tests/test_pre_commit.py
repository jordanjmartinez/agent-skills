"""Make real commits in a temporary repository that uses the pre-commit hook.

Stand-ins replace the harness check and the test run. With the real ones, the
hook would run these tests, which would run the hook again without end.
"""

import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

ROOT = Path(__file__).resolve().parents[2]
# Fails when a text file beside the scripts folder contains the given word. It
# also records the folder it ran in, so a test can look for that folder later.
STAND_IN = """\
import os, sys
from pathlib import Path
root = Path(__file__).resolve().parents[{levels}]
Path(os.environ["HOME"], "checked-folder").write_text(str(root))
if any("{word}" in path.read_text() for path in root.glob("*.txt")):
    sys.exit("Stand-in found: {word}")
"""


class PreCommitTests(TestCase):
    def setUp(self) -> None:
        folder = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.home = folder / "home"
        self.home.mkdir()
        self.repository = folder / "repository"
        self.write("hooks/pre-commit", "")
        shutil.copy(ROOT / "hooks/pre-commit", self.repository / "hooks/pre-commit")
        self.write("scripts/check-harness.py", STAND_IN.format(levels=1, word="broken"))
        self.write("scripts/tests/run.py", STAND_IN.format(levels=2, word="failing"))
        self.write(".gitignore", ".venv/\n")
        self.write("note.txt", "first\n")
        self.write("other.txt", "first\n")
        self.python = self.repository / ".venv/bin/python"
        self.python.parent.mkdir(parents=True)
        self.python.symlink_to(sys.executable)

        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.invalid")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "First version")
        self.git("config", "core.hooksPath", "hooks")

    def write(self, relative_path: str, content: str) -> None:
        path = self.repository / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def run_git(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            ["git", *arguments],
            cwd=self.repository,
            env={"HOME": str(self.home), "PATH": "/usr/bin:/bin"},
            capture_output=True,
            text=True,
            check=False,
        )

    def git(self, *arguments: str) -> str:
        result = self.run_git(*arguments)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def assert_commits(self, *arguments: str) -> None:
        result = self.run_git("commit", "-m", "Change", *arguments)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.git("log", "-1", "--format=%s"), "Change\n")

    def assert_blocked(self, reason: str, *arguments: str) -> None:
        result = self.run_git("commit", "-m", "Change", *arguments)
        self.assertNotEqual(result.returncode, 0, "The commit was not stopped")
        self.assertIn(reason, result.stderr)
        self.assertEqual(self.git("log", "-1", "--format=%s"), "First version\n")

    def test_blocks_broken_staged_content_that_is_fixed_on_disk(self) -> None:
        self.write("note.txt", "broken\n")
        self.git("add", "note.txt")
        self.write("note.txt", "fixed\n")

        self.assert_blocked("Stand-in found: broken")

    def test_commits_good_staged_content_that_is_broken_on_disk(self) -> None:
        self.write("note.txt", "good\n")
        self.git("add", "note.txt")
        self.write("note.txt", "broken\n")

        self.assert_commits()

        self.assertEqual(self.git("show", "HEAD:note.txt"), "good\n")
        self.assertEqual((self.repository / "note.txt").read_text(encoding="utf-8"), "broken\n")

    def test_commit_all_checks_changes_that_were_not_staged_first(self) -> None:
        self.write("note.txt", "broken\n")

        self.assert_blocked("Stand-in found: broken", "--all")

    def test_commit_of_one_file_ignores_other_staged_files(self) -> None:
        self.write("other.txt", "broken\n")
        self.git("add", "other.txt")
        self.write("note.txt", "good\n")

        self.assert_commits("note.txt")

        self.assertEqual(self.git("show", "HEAD:other.txt"), "first\n")

    def test_commit_of_one_file_checks_that_file(self) -> None:
        self.write("note.txt", "broken\n")

        self.assert_blocked("Stand-in found: broken", "note.txt")

    def test_blocks_when_the_tests_fail(self) -> None:
        self.write("note.txt", "failing\n")
        self.git("add", "note.txt")

        self.assert_blocked("Stand-in found: failing")

    def test_blocks_when_this_mac_is_not_set_up_for_editing(self) -> None:
        self.python.unlink()
        self.write("note.txt", "good\n")
        self.git("add", "note.txt")

        self.assert_blocked('Follow "Edit on another Mac" in README.md first.')

    def test_removes_the_temporary_folder(self) -> None:
        for content in ("good", "broken", "failing"):
            with self.subTest(content):
                self.write("note.txt", content)
                self.git("add", "note.txt")

                self.run_git("commit", "-m", "Change")

                record = self.home / "checked-folder"
                checked_folder = Path(record.read_text(encoding="utf-8"))
                record.unlink()
                self.assertNotEqual(checked_folder, self.repository)
                self.assertFalse(checked_folder.exists(), checked_folder)

    def test_a_repository_made_by_a_check_cannot_change_the_commit(self) -> None:
        self.write(
            "scripts/tests/run.py",
            "import pathlib, subprocess\n"
            "pathlib.Path('added-by-check.txt').write_text('good')\n"
            "for command in (['init', '-q'], ['add', 'added-by-check.txt']):\n"
            "    subprocess.run(['git', *command], check=True)\n",
        )

        self.assert_commits("--all")

        self.assertNotIn("added-by-check.txt", self.git("ls-tree", "--name-only", "HEAD"))


class TestRunTests(TestCase):
    """Run a copy of run.py beside small sample tests."""

    def setUp(self) -> None:
        self.root = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.harness_tests = self.root / "scripts/tests"
        self.renderer_tests = self.root / "skills/code-tracing/tests"
        self.write_test(self.harness_tests / "test_harness.py", "pass")
        self.write_test(self.renderer_tests / "test_renderer.py", "pass")
        shutil.copy(ROOT / "scripts/tests/run.py", self.harness_tests)

    def write_test(self, path: Path, body: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            "from unittest import TestCase\n"
            f"class SampleTests(TestCase):\n    def test_sample(self):\n        {body}\n",
            encoding="utf-8",
        )

    def run_tests(self) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-B", str(self.harness_tests / "run.py")],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_runs_the_harness_and_renderer_tests(self) -> None:
        result = self.run_tests()

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("All 2 tests", result.stdout)

    def test_fails_when_a_renderer_test_fails(self) -> None:
        self.write_test(self.renderer_tests / "test_renderer.py", "self.fail('Renderer defect')")

        result = self.run_tests()

        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("Renderer defect", result.stdout)

    def test_fails_when_either_folder_has_no_tests(self) -> None:
        for test_file in (
            self.harness_tests / "test_harness.py",
            self.renderer_tests / "test_renderer.py",
        ):
            with self.subTest(test_file.name):
                saved = test_file.read_text(encoding="utf-8")
                test_file.unlink()

                result = self.run_tests()

                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                self.assertIn(f"No tests were found in {test_file.parent}", result.stderr)
                test_file.write_text(saved, encoding="utf-8")

    def test_fails_when_the_renderer_test_folder_is_missing(self) -> None:
        shutil.rmtree(self.renderer_tests)

        result = self.run_tests()

        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(str(self.renderer_tests), result.stderr)
