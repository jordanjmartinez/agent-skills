import json
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

SCRIPT = Path(__file__).resolve().parents[1] / "guard-tester-writes.py"
ALLOWED = 0
BLOCKED = 2


class GuardTesterWritesTests(TestCase):
    def setUp(self) -> None:
        temp_dir = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.root = temp_dir / "agents"
        (self.root / "scripts").mkdir(parents=True)
        (self.root / "evals").mkdir()
        self.script = shutil.copy(SCRIPT, self.root / "scripts")
        self.workspace = temp_dir / "case"
        self.workspace.mkdir()
        self.outside = temp_dir / "outside"
        self.outside.mkdir()

    def assign(self, folder: Path | str) -> None:
        (self.root / "evals" / ".assigned-workspace").write_text(f"{folder}\n")

    def run_guard(self, standard_input: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-B", self.script],
            input=standard_input,
            capture_output=True,
            text=True,
            check=False,
        )

    def exit_code(self, file_path: Path | str) -> int:
        call = {"tool_name": "Write", "tool_input": {"file_path": str(file_path)}}
        return self.run_guard(json.dumps(call)).returncode

    def test_allows_new_and_nested_files_in_the_assigned_folder(self) -> None:
        self.assign(self.workspace)
        self.assertEqual(self.exit_code(self.workspace / "notes.md"), ALLOWED)
        self.assertEqual(self.exit_code(self.workspace / "new" / "notes.md"), ALLOWED)

    def test_blocks_everything_when_no_folder_is_assigned(self) -> None:
        self.assertEqual(self.exit_code(self.workspace / "notes.md"), BLOCKED)

    def test_blocks_paths_outside_the_assigned_folder(self) -> None:
        self.assign(self.workspace)
        for path in (
            self.outside / "notes.md",
            self.workspace / ".." / "outside" / "notes.md",
            self.workspace.with_name("case-2") / "notes.md",
            self.root / "evals" / ".assigned-workspace",
        ):
            with self.subTest(path=path):
                self.assertEqual(self.exit_code(path), BLOCKED)

    def test_blocks_links_that_lead_outside(self) -> None:
        self.assign(self.workspace)
        (self.workspace / "folder-link").symlink_to(self.outside)
        (self.outside / "real.md").write_text("keep")
        (self.workspace / "file-link.md").symlink_to(self.outside / "real.md")
        self.assertEqual(self.exit_code(self.workspace / "folder-link" / "x.md"), BLOCKED)
        self.assertEqual(self.exit_code(self.workspace / "file-link.md"), BLOCKED)

    def test_blocks_an_unsafe_assignment(self) -> None:
        for folder in ("", "relative", "/", "/tmp", Path.home(), self.outside / "missing"):
            with self.subTest(folder=folder):
                self.assign(folder)
                self.assertEqual(self.exit_code(Path(folder) / "notes.md"), BLOCKED)

    def test_blocks_unreadable_input(self) -> None:
        self.assign(self.workspace)
        for text in ("", "not json", "[]", '{"tool_input": {}}'):
            with self.subTest(text=text):
                self.assertEqual(self.run_guard(text).returncode, BLOCKED)

    def test_explains_why_a_write_was_blocked(self) -> None:
        result = self.run_guard('{"tool_input": {"file_path": "/etc/hosts"}}')
        self.assertIn("no test folder is assigned", result.stderr)
