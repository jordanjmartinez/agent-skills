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
        self.write("evals/cases/alpha/first.request.txt", "Do the first thing.\n")
        self.write("evals/cases/alpha/expected.txt", "first: Does the first thing.\n")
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

    def test_reports_a_request_without_an_expected_result(self) -> None:
        self.write("evals/cases/alpha/second.request.txt", "Do the second thing.\n")

        self.assert_problem("alpha/second: has a request but no expected result")

    def test_reports_an_expected_result_without_a_request(self) -> None:
        self.write(
            "evals/cases/alpha/expected.txt",
            "first: Does the first thing.\nsecond: Does the second thing.\n",
        )

        self.assert_problem("alpha/second: has an expected result but no request")

    def test_accepts_every_expected_result_label(self) -> None:
        self.write("evals/cases/alpha/second.request.txt", "Do the second thing.\n")
        self.write("evals/cases/alpha/third.request.txt", "Do the third thing.\n")
        self.write(
            "evals/cases/alpha/expected.txt",
            "all cases: Changes no file.\n"
            "first: Does the first thing.\n"
            "\n"
            "second, voice: Uses short sentences.\n"
            "second, technical: Names the cause.\n"
            "third (skill in effect: implement): Does the third thing.\n",
        )

        result = self.run_script("check-harness.py")

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_does_not_count_a_line_without_a_colon_as_a_case_result(self) -> None:
        self.write("evals/cases/alpha/expected.txt", "first, does the first thing\n")

        self.assert_problem("alpha/first: has a request but no expected result")
        self.assert_problem("alpha/first, does the first thing: has an expected result but no request")

    def test_does_not_count_a_shared_line_as_a_case_result(self) -> None:
        self.write("evals/cases/alpha/expected.txt", "all cases: Changes no file.\n")

        self.assert_problem("alpha/first: has a request but no expected result")

    def test_reports_a_request_in_a_folder_without_expected_results(self) -> None:
        (self.root / "evals/cases/alpha/expected.txt").unlink()

        self.assert_problem("alpha/first: has a request but no expected result")

    def test_reports_a_missing_cases_folder(self) -> None:
        shutil.rmtree(self.root / "evals/cases")

        self.assert_problem("evals/cases is missing")

    def test_ignores_loose_files_beside_the_case_folders(self) -> None:
        self.write("evals/cases/.DS_Store", "")

        result = self.run_script("check-harness.py")

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_explains_the_setup_when_the_packages_are_missing(self) -> None:
        result = self.run_script("check-harness.py", python=APPLE_PYTHON)

        self.assertEqual(result.returncode, 2)
        self.assertIn("not set up for editing", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
