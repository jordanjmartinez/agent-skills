import subprocess
import sys
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory
from unittest import TestCase

SCRIPT_PATH = Path(__file__).resolve().parents[1] / "validate-harness.py"


class DiscoverSkillDirsTests(TestCase):
    def test_returns_only_immediate_directories_in_name_order(self) -> None:
        with TemporaryDirectory() as temp_dir:
            skills_dir = Path(temp_dir)
            (skills_dir / "zebra").mkdir()
            (skills_dir / "alpha").mkdir()
            (skills_dir / "alpha" / "nested").mkdir()
            (skills_dir / "notes.txt").touch()

            discover_skill_dirs = run_path(SCRIPT_PATH)["discover_skill_dirs"]

            self.assertEqual(
                discover_skill_dirs(skills_dir),
                [skills_dir / "alpha", skills_dir / "zebra"],
            )


class ValidateHarnessTests(TestCase):
    def setUp(self) -> None:
        self.skills_dir = Path(self.enterContext(TemporaryDirectory()))

    def write_skill(self, directory_name: str, content: str) -> Path:
        skill_dir = self.skills_dir / directory_name
        skill_dir.mkdir(exist_ok=True)
        skill_file = skill_dir / "SKILL.md"
        skill_file.write_text(content, encoding="utf-8")
        return skill_file

    def run_validator(self) -> subprocess.CompletedProcess[str]:
        command = [
            sys.executable,
            str(SCRIPT_PATH),
            "--skills-dir",
            str(self.skills_dir),
        ]
        return subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=False,
        )

    def write_document(self, relative_path: str, content: str) -> Path:
        path = self.skills_dir / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def write_valid_skill(self, name: str, body: str = "") -> Path:
        return self.write_skill(
            name, f"---\nname: {name}\ndescription: Example skill\n---\n{body}"
        )

    def test_resolves_nested_relative_cross_skill_and_same_page_links(self) -> None:
        # Use an angle-bracket destination for a filename containing spaces.
        self.write_valid_skill(
            "alpha",
            "# Start here\n[Guide](<references/Read me.md#repeat-1>)\n",
        )
        self.write_valid_skill("bravo", "Another skill\n=============\n")
        self.write_document(
            "alpha/references/Read me.md",
            "## Repeat\n## Repeat\n"
            "[Start](../SKILL.md#start-here)\n"
            "[Other][bravo]\n[Same page](#repeat)\n\n"
            "[bravo]: ../../bravo/SKILL.md#another-skill\n",
        )

        result = self.run_validator()

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")

    def test_reports_every_broken_link_with_its_source_line(self) -> None:
        skill = self.write_valid_skill(
            "alpha",
            "First line of a paragraph.\n"
            "Second line has [missing](references/missing.md).\n\n"
            "| Name | Guide |\n| --- | --- |\n"
            "| A | [wrong branch](../bravoo/SKILL.md) |\n",
        )
        guide = self.write_document(
            "alpha/references/guide.md",
            "# Actual heading\n"
            "[Wrong section](#wrong-section)\n"
            "[Wrong skill section](../SKILL.md#absent)\n",
        )

        result = self.run_validator()

        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertEqual(
            result.stderr.splitlines(),
            [
                f"{skill}:6: 'references/missing.md': target does not exist",
                f"{skill}:10: '../bravoo/SKILL.md': target does not exist",
                f"{guide}:2: '#wrong-section': section anchor does not exist",
                f"{guide}:3: '../SKILL.md#absent': section anchor does not exist",
            ],
        )

    def test_ignores_external_urls_and_markdown_examples(self) -> None:
        self.write_valid_skill(
            "alpha",
            "[Remote](https://example.invalid/guide.md#unknown)\n"
            "[Remote relative URL](//example.invalid/guide.md)\n"
            "[Contact](mailto:author@example.invalid)\n"
            "Output: `docs/agents/domain.md` and `[example](missing.md)`.\n\n"
            "~~~markdown\n"
            "[Project glossary](./src/orders/GLOSSARY.md)\n"
            "~~~\n",
        )
        self.write_document(
            "alpha/references/template.md",
            "    [Indented example](./docs/agents/issue-tracker.md)\n\n"
            "````markdown\n```\n[Still fenced](missing.md)\n````\n",
        )

        result = self.run_validator()

        self.assertEqual(result.returncode, 0, result.stderr)

    def test_reports_reference_style_links_to_headings_inside_examples(self) -> None:
        skill = self.write_valid_skill(
            "alpha",
            "[Example section][example]\n\n"
            "[example]: references/guide.md#example\n",
        )
        self.write_document(
            "alpha/references/guide.md",
            "# Real heading\n\n```markdown\n# Example\n```\n",
        )

        result = self.run_validator()

        self.assertEqual(result.returncode, 1)
        self.assertEqual(
            result.stderr,
            f"{skill}:5: 'references/guide.md#example': section anchor does not exist\n",
        )

    def test_accepts_explicit_html_anchors_in_markdown(self) -> None:
        self.write_valid_skill(
            "alpha",
            "[ID](references/guide.md#setup-steps)\n"
            "[Named anchor](references/guide.md#legacy-steps)\n",
        )
        self.write_document(
            "alpha/references/guide.md",
            '<a id="setup-steps"></a>\n\n'
            'See <a name="legacy-steps"></a> the original instructions.\n',
        )

        result = self.run_validator()

        self.assertEqual(result.returncode, 0, result.stderr)

    def test_accepts_encoded_characters_in_a_heading_link(self) -> None:
        self.write_valid_skill("alpha", "[Coffee](references/guide.md#caf%C3%A9)\n")
        self.write_document("alpha/references/guide.md", "# Café\n")

        result = self.run_validator()

        self.assertEqual(result.returncode, 0, result.stderr)

    def test_reports_misplaced_companions_and_preserves_runtime_assets(self) -> None:
        self.write_valid_skill("alpha", "[Runner](scripts/runner.sh)\n")
        misplaced = self.write_document("alpha/guide.md", "# Guide\n")
        nested = self.write_document("alpha/notes/extra.md", "# Extra\n")
        self.write_document("alpha/references/deep/guide.md", "# Valid\n")
        self.write_document("alpha/agents/openai.yaml", "policy: {}\n")
        self.write_document("alpha/scripts/runner.sh", "#!/bin/sh\n")

        result = self.run_validator()

        self.assertEqual(result.returncode, 1)
        self.assertEqual(
            result.stderr.splitlines(),
            [
                f"{misplaced}:1: 'guide.md': companion must be under references/",
                f"{nested}:1: 'notes/extra.md': companion must be under references/",
            ],
        )

    def test_accepts_multiline_description_and_extra_fields(self) -> None:
        self.write_skill(
            "alpha",
            "---\nname: alpha\ndescription: |\n  First line.\n  Second line.\n"
            "disable-model-invocation: true\n---\n\n# Alpha\n---\n",
        )
        self.write_document(
            "alpha/agents/openai.yaml", "policy:\n  allow_implicit_invocation: false\n"
        )

        result = self.run_validator()

        self.assertEqual(result.returncode, 0)
        self.assertIn("Validated 1 skill", result.stdout)
        self.assertEqual(result.stderr, "")

    def test_reports_all_invalid_skill_files_in_name_order(self) -> None:
        malformed = self.write_skill("delta", "---\nname: [delta\n---\n")
        missing_close = self.write_skill("charlie", "---\nname: charlie\n")
        missing_open = self.write_skill(
            "bravo", "# Bravo\n---\nname: bravo\n---\n"
        )
        (self.skills_dir / "alpha").mkdir()
        missing_file = self.skills_dir / "alpha" / "SKILL.md"

        result = self.run_validator()

        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertEqual(
            result.stderr.splitlines(),
            [
                f"{missing_file}: Expected a SKILL.md file",
                f"{missing_open}: Missing opening YAML frontmatter delimiter "
                "(---)",
                f"{missing_close}: Missing closing YAML frontmatter delimiter "
                "(---)",
                f"{malformed}: Invalid YAML frontmatter",
            ],
        )

    def test_reports_invalid_explicit_yaml_values(self) -> None:
        for value in ("!!bool maybe", "!!int ''", "!!timestamp 2026-02-30"):
            with self.subTest(value=value):
                skill_file = self.write_skill(
                    "alpha", f"---\nname: alpha\ndescription: {value}\n---\n"
                )

                result = self.run_validator()

                self.assertEqual(result.returncode, 1)
                self.assertEqual(
                    result.stderr, f"{skill_file}: Invalid YAML frontmatter\n"
                )

    def test_reports_codex_settings_that_are_not_valid_yaml(self) -> None:
        self.write_valid_skill("alpha")
        settings = self.write_document("alpha/agents/openai.yaml", "policy: [\n")

        result = self.run_validator()

        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stderr, f"{settings}: Invalid YAML settings\n")

    def test_rejects_frontmatter_that_is_not_a_mapping(self) -> None:
        for content in ("", "- alpha\n", "alpha\n"):
            with self.subTest(content=content):
                skill_file = self.write_skill("alpha", f"---\n{content}---\n")

                result = self.run_validator()

                self.assertEqual(result.returncode, 1)
                self.assertEqual(
                    result.stderr,
                    f"{skill_file}: YAML frontmatter must be a mapping\n",
                )

    def test_requires_nonblank_string_fields(self) -> None:
        for field in ("name", "description"):
            for invalid_line in ("", f"{field}: '  '\n", f"{field}: 123\n"):
                with self.subTest(field=field, invalid_line=invalid_line):
                    valid_line = (
                        "description: Example skill\n"
                        if field == "name"
                        else "name: alpha\n"
                    )
                    skill_file = self.write_skill(
                        "alpha", f"---\n{valid_line}{invalid_line}---\n"
                    )

                    result = self.run_validator()

                    self.assertEqual(result.returncode, 1)
                    self.assertEqual(
                        result.stderr,
                        f"{skill_file}: '{field}' must be a nonblank string\n",
                    )

    def test_reports_a_name_mismatch_and_an_invalid_description(self) -> None:
        skill_file = self.write_skill(
            "alpha", "---\nname: Alpha\ndescription: false\n---\n"
        )

        result = self.run_validator()

        self.assertEqual(result.returncode, 1)
        self.assertEqual(
            result.stderr.splitlines(),
            [
                f"{skill_file}: 'name' must match directory name 'alpha' "
                "(found 'Alpha')",
                f"{skill_file}: 'description' must be a nonblank string",
            ],
        )

    def test_returns_status_two_when_the_scan_cannot_start(self) -> None:
        self.skills_dir = self.skills_dir / "unavailable"
        for create_file in (False, True):
            with self.subTest(create_file=create_file):
                if create_file:
                    self.skills_dir.touch()

                result = self.run_validator()

                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                self.assertIn(f"Cannot scan {self.skills_dir}", result.stderr)
                self.assertNotIn("Traceback", result.stderr)
