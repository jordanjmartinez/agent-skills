import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

SCRIPTS_DIR = Path(__file__).resolve().parents[1]
APPLE_PYTHON = "/usr/bin/python3"


class CheckHarnessTests(TestCase):
    def setUp(self) -> None:
        self.root = Path(self.enterContext(TemporaryDirectory())).resolve() / "agents"
        (self.root / "scripts").mkdir(parents=True)
        for script in SCRIPTS_DIR.glob("*.py"):
            shutil.copy(script, self.root / "scripts")
        self.write("instructions/shared.md", "# Shared rules\n")
        self.write("agents/helper/AGENT.md", '+++\nname = "helper"\ndescription = "Helps"\n+++\nHelp.\n')
        self.write("agents/helper/claude.json", "{}")
        self.write("agents/helper/copilot.json", "{}")
        self.write_skill("alpha", manual=True, codex_manual=True)
        self.run_script("build.py")

    def write(self, relative_path: str, content: str) -> None:
        path = self.root / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def write_skill(self, name: str, manual: bool, codex_manual: bool) -> None:
        setting = "disable-model-invocation: true\n" if manual else ""
        self.write(
            f"skills/{name}/SKILL.md",
            f"---\nname: {name}\ndescription: Example\n{setting}---\nBody\n",
        )
        self.write(
            f"skills/{name}/agents/openai.yaml",
            f"policy:\n  allow_implicit_invocation: {str(not codex_manual).lower()}\n",
        )

    def run_script(
        self, name: str, *arguments: str, python: str = sys.executable
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [python, "-B", str(self.root / "scripts" / name), *arguments],
            capture_output=True,
            text=True,
            check=False,
        )

    def assert_problem(self, expected: str) -> None:
        result = self.run_script("check-harness.py")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(expected, result.stdout)
        self.assertEqual(result.stdout.count("PROBLEM"), 1, result.stdout)

    def test_passes_when_everything_is_built(self) -> None:
        result = self.run_script("check-harness.py")

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("PROBLEM", result.stdout)

    def test_reports_a_broken_skill_file(self) -> None:
        self.write("skills/alpha/SKILL.md", "---\nname: alpha\ndisable-model-invocation: true\n---\n")

        self.assert_problem("'description' must be a nonblank string")

    def test_reports_instructions_that_were_not_rebuilt(self) -> None:
        self.write("instructions/shared.md", "# New shared rules\n")

        self.assert_problem("Out of date: built/copilot/copilot-instructions.md")

    def test_reports_an_agent_that_was_not_rebuilt(self) -> None:
        self.write("built/codex/agents/helper.toml", "old")

        self.assert_problem("Out of date: built/codex/agents/helper.toml")

    def test_reports_a_built_file_for_a_retired_agent(self) -> None:
        shutil.rmtree(self.root / "agents" / "helper")

        self.assert_problem("Out of date: built/claude/agents/helper.md")

    def test_reports_a_skill_that_is_manual_in_only_some_hosts(self) -> None:
        self.write_skill("beta", manual=True, codex_manual=False)

        self.assert_problem("beta: SKILL.md and agents/openai.yaml disagree")

    def test_compares_the_values_that_yaml_reads(self) -> None:
        self.write_skill("beta", manual=True, codex_manual=False)
        self.write(
            "skills/beta/SKILL.md",
            "---\nname: beta\ndescription: Example\ndisable-model-invocation: True\n---\nBody\n",
        )

        self.assert_problem("beta: SKILL.md and agents/openai.yaml disagree")

    def test_reads_codex_settings_as_yaml(self) -> None:
        self.write(
            "skills/alpha/agents/openai.yaml",
            "policy:\n  allow_implicit_invocation: False\n",
        )

        result = self.run_script("check-harness.py")

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_reports_a_skill_that_is_manual_only_in_codex(self) -> None:
        self.write_skill("beta", manual=False, codex_manual=True)

        self.assert_problem("beta: SKILL.md and agents/openai.yaml disagree")

    def test_reports_a_manual_skill_without_codex_settings(self) -> None:
        self.write_skill("beta", manual=True, codex_manual=True)
        (self.root / "skills/beta/agents/openai.yaml").unlink()

        self.assert_problem("beta: SKILL.md and agents/openai.yaml disagree")

    def test_explains_the_setup_when_the_packages_are_missing(self) -> None:
        result = self.run_script("check-harness.py", python=APPLE_PYTHON)

        self.assertEqual(result.returncode, 2)
        self.assertIn("not set up for editing", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
