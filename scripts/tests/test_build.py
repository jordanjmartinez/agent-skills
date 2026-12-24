import json
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

SCRIPT = Path(__file__).resolve().parents[1] / "build.py"
AGENT = '+++\nname = "helper"\ndescription = "Helps"\n+++\nUse "quotes" and C:\\paths.\n'


class BuildTests(TestCase):
    def setUp(self) -> None:
        self.root = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.write("instructions/shared.md", "# Shared rules\n")
        self.write("instructions/claude-only.md", "## Claude only\n")
        self.write("agents/helper/AGENT.md", AGENT)
        self.write("agents/helper/claude.json", '{"tools": ["Read"]}')
        self.write("agents/helper/codex.toml", "[features]\napps = false\n")
        self.write("agents/helper/copilot.json", '{"tools": ["read"]}')
        (self.root / "scripts").mkdir()
        self.script = shutil.copy(SCRIPT, self.root / "scripts")

    def write(self, relative_path: str, content: str) -> None:
        path = self.root / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def built(self, relative_path: str) -> str:
        return (self.root / "built" / relative_path).read_text(encoding="utf-8")

    def run_build(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-B", self.script, *arguments],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_puts_shared_rules_everywhere_and_host_rules_only_in_that_host(self) -> None:
        result = self.run_build()

        self.assertEqual(result.returncode, 0, result.stderr)
        files = ("claude/CLAUDE.md", "codex/AGENTS.md", "copilot/copilot-instructions.md")
        for file in files:
            self.assertIn("# Shared rules", self.built(file))
        self.assertIn("## Claude only", self.built("claude/CLAUDE.md"))
        self.assertNotIn("## Claude only", self.built("codex/AGENTS.md"))
        self.assertEqual(self.run_build("--check").returncode, 0)

    def test_keeps_agent_text_and_adds_each_hosts_settings(self) -> None:
        self.run_build()

        codex = tomllib.loads(self.built("codex/agents/helper.toml"))
        self.assertEqual(codex["developer_instructions"], 'Use "quotes" and C:\\paths.\n')
        self.assertEqual(codex["features"], {"apps": False})
        for file, tool in (("claude/agents/helper.md", "Read"), ("copilot/agents/helper.agent.md", "read")):
            text = self.built(file)
            self.assertIn(f'"tools": {json.dumps([tool])}', text)
            self.assertTrue(text.endswith('Use "quotes" and C:\\paths.\n'))

    def test_check_reports_a_source_change_without_writing(self) -> None:
        self.run_build()
        before = self.built("codex/AGENTS.md")
        self.write("instructions/shared.md", "# New shared rules\n")

        result = self.run_build("--check")

        self.assertEqual(result.returncode, 1)
        self.assertIn("Out of date: built/codex/AGENTS.md", result.stdout)
        self.assertEqual(self.built("codex/AGENTS.md"), before)

    def test_removes_the_built_files_of_a_retired_agent(self) -> None:
        self.run_build()
        shutil.rmtree(self.root / "agents" / "helper")

        self.run_build()

        self.assertFalse((self.root / "built/codex/agents/helper.toml").exists())
        self.assertTrue((self.root / "built/codex/AGENTS.md").exists())

    def test_reports_a_bad_source_without_a_traceback_or_a_partial_build(self) -> None:
        bad_sources = {
            "instructions/shared.md": "\n",
            "agents/helper/AGENT.md": "No frontmatter\n",
            "agents/helper/codex.toml": 'name = "other"\n',
            "agents/helper/claude.json": "not json",
        }
        for path, content in bad_sources.items():
            with self.subTest(path=path):
                original = (self.root / path).read_text(encoding="utf-8")
                self.write(path, content)

                result = self.run_build()

                self.assertEqual(result.returncode, 2)
                self.assertNotIn("Traceback", result.stderr)
                self.assertFalse((self.root / "built").exists())
                self.write(path, original)

    def test_rejects_host_settings_that_override_the_shared_name(self) -> None:
        for file in ("claude.json", "copilot.json"):
            with self.subTest(file=file):
                path = f"agents/helper/{file}"
                original = (self.root / path).read_text(encoding="utf-8")
                self.write(path, '{"name": "other"}')

                result = self.run_build()

                self.assertEqual(result.returncode, 2)
                self.assertIn(f"{file} must be an object with no shared fields", result.stderr)
                self.write(path, original)
