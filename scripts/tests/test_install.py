"""Run install.sh and update.sh as a user would.

Each test gets its own home folder, and a local Git repository stands in for
GitHub. The environment holds only Apple's tools, as on a new Mac, so the
installer runs on Apple's Python and never sees the real home folder.
"""

import hashlib
import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
INSTALLER = ROOT / "scripts/install.py"
PUBLISHED = (
    ".gitignore", "CODING-STANDARDS.md", "install.sh", "update.sh",
    "agents", "built", "evals", "instructions", "scripts", "settings", "skills",
)
APPLE_PATH = "/usr/bin:/bin:/usr/sbin:/sbin"
STOPPED = 2
INSTRUCTION_FILES = {
    "claude": ".claude/CLAUDE.md",
    "codex": ".codex/AGENTS.md",
    "copilot": ".copilot/copilot-instructions.md",
}


class HarnessTestCase(TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        """Publish the first version once. Each test then works on its own copy."""
        cls.template = Path(cls.enterClassContext(TemporaryDirectory())).resolve() / "template"
        development = cls.template / "development"
        development.mkdir(parents=True)
        for name in PUBLISHED:
            source = ROOT / name
            if source.is_dir():
                ignored = shutil.ignore_patterns("__pycache__", ".assigned-workspace")
                shutil.copytree(source, development / name, ignore=ignored)
            else:
                shutil.copy(source, development / name)

        def git(*arguments: str) -> None:
            environment = {"HOME": str(cls.template), "PATH": APPLE_PATH}
            subprocess.run(["git", *arguments], cwd=development, env=environment, check=True)

        git("init", "-q", "-b", "main")
        git("config", "user.name", "Test")
        git("config", "user.email", "test@example.invalid")
        git("init", "-q", "--bare", "-b", "main", "../github.git")
        # A relative address keeps working after both folders are copied.
        git("remote", "add", "origin", "../github.git")
        git("add", "-A")
        git("commit", "-q", "-m", "First version")
        git("push", "-q", "origin", "main")
        git("gc", "-q")

    def setUp(self) -> None:
        folder = Path(self.enterContext(TemporaryDirectory())).resolve()
        shutil.copytree(self.template, folder, dirs_exist_ok=True)
        self.development = folder / "development"
        self.github = folder / "github.git"
        self.home = folder / "home"
        self.home.mkdir()
        self.live = self.home / ".agents"
        self.environment = {
            "HOME": str(self.home),
            "PATH": APPLE_PATH,
            "TMPDIR": str(folder),
            "AGENT_SKILLS_REPO": str(self.github),
        }

    def run_command(self, *command: str, **options) -> subprocess.CompletedProcess[str]:
        options.setdefault("cwd", self.home)
        return subprocess.run(
            command, capture_output=True, text=True, env=self.environment, check=False, **options
        )

    def git(self, *arguments: str, repository: Path | None = None) -> str:
        result = self.run_command("git", *arguments, cwd=repository or self.development)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.strip()

    def publish(self, message: str) -> None:
        """Commit everything in the development repository and push it."""
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)
        self.git("push", "-q", "origin", "main")

    def install(self, *hosts: str) -> subprocess.CompletedProcess[str]:
        """Run the published installer from standard input, as `curl | bash` does."""
        script = (ROOT / "install.sh").read_text(encoding="utf-8")
        return self.run_command("/bin/bash", "-s", "--", *hosts, input=script)

    def update(self) -> subprocess.CompletedProcess[str]:
        return self.run_command(str(self.live / "update.sh"))

    def live_check(self) -> subprocess.CompletedProcess[str]:
        return self.run_command("python3", str(self.live / "scripts/install.py"), "check")

    def assert_succeeds(self, result: subprocess.CompletedProcess[str]) -> None:
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def assert_stops(self, result: subprocess.CompletedProcess[str], reason: str) -> None:
        self.assertEqual(result.returncode, STOPPED, result.stdout + result.stderr)
        self.assertIn(reason, result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def snapshot(self) -> dict[str, tuple]:
        """Return every path in the home folder with its content or link target."""
        found = {}
        for path in sorted(self.home.rglob("*")):
            name = str(path.relative_to(self.home))
            if name.startswith(".agents/.git/"):
                continue
            if path.is_symlink():
                found[name] = ("link", os.readlink(path))
            elif path.is_file():
                found[name] = ("file", path.read_bytes(), path.stat().st_mtime_ns)
            else:
                found[name] = ("folder",)
        return found

    def write(self, path: Path, content: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")


class InstallTests(HarnessTestCase):
    def assert_host_matches_build(self, host: str) -> None:
        built = self.development / "built" / host
        files = [path for path in built.rglob("*") if path.is_file()]
        self.assertGreater(len(files), 1)
        for file in files:
            installed = self.home / f".{host}" / file.relative_to(built)
            self.assertEqual(installed.read_bytes(), file.read_bytes(), installed)

    def test_installs_one_host_and_leaves_the_others_alone(self) -> None:
        for host in INSTRUCTION_FILES:
            with self.subTest(host=host):
                shutil.rmtree(self.home)
                self.home.mkdir()

                self.assert_succeeds(self.install(host))

                self.assert_host_matches_build(host)
                self.assertFalse(self.live.is_symlink())
                self.assertTrue((self.live / "CODING-STANDARDS.md").is_file())
                self.assertEqual({p.name for p in self.home.iterdir()}, {".agents", f".{host}"})
                self.assert_succeeds(self.live_check())

    def test_claude_gets_a_working_link_to_every_skill(self) -> None:
        self.install("claude")

        skills = {path.name for path in (self.development / "skills").iterdir()}
        links = {path.name: path for path in (self.home / ".claude/skills").iterdir()}
        self.assertEqual(links.keys(), skills)
        for name, link in links.items():
            self.assertEqual(os.readlink(link), str(self.live / "skills" / name))
            self.assertTrue((link / "SKILL.md").is_file())

    def test_adds_a_second_host_later(self) -> None:
        self.assert_succeeds(self.install("claude"))
        self.assert_succeeds(self.install("codex"))

        self.assert_host_matches_build("claude")
        self.assert_host_matches_build("codex")
        self.assertFalse((self.home / ".copilot").exists())
        check = self.live_check()
        self.assertEqual(check.stdout.split(), ["OK", "claude", "OK", "codex"])

    def test_installs_several_or_all_hosts_at_once(self) -> None:
        self.assert_succeeds(self.install("codex", "copilot"))
        self.assertFalse((self.home / ".claude").exists())

        self.assert_succeeds(self.install("all"))
        for host in INSTRUCTION_FILES:
            self.assert_host_matches_build(host)

    def test_running_it_again_changes_nothing(self) -> None:
        self.install("all")
        before = self.snapshot()

        result = self.install("all")

        self.assert_succeeds(result)
        self.assertEqual(result.stdout.count("already up to date"), 3)
        after = self.snapshot()
        record = ".agents/.installed.json"
        self.assertEqual(before.pop(record)[1], after.pop(record)[1])
        self.assertEqual(before, after)

    def test_adds_permission_rules_and_keeps_other_settings(self) -> None:
        settings = self.home / ".claude/settings.json"
        mine = {"model": "opus", "permissions": {"ask": ["Bash(rm *)"], "deny": ["Read(~/.ssh/**)"]}}
        self.write(settings, json.dumps(mine))
        settings.chmod(0o640)

        self.assert_succeeds(self.install("claude"))

        saved = json.loads(settings.read_text(encoding="utf-8"))
        self.assertEqual(saved["model"], "opus")
        self.assertEqual(saved["permissions"]["deny"], ["Read(~/.ssh/**)"])
        self.assertEqual(saved["permissions"]["ask"][0], "Bash(rm *)")
        self.assertIn("Bash(git push *)", saved["permissions"]["ask"])
        self.assertIn("Read(~/.agents/**)", saved["permissions"]["allow"])
        self.assertEqual(settings.stat().st_mode & 0o777, 0o640)

    def test_uses_a_host_folder_set_by_its_variable(self) -> None:
        self.environment["CODEX_HOME"] = str(self.home / "elsewhere")

        self.assert_succeeds(self.install("codex"))

        self.assertTrue((self.home / "elsewhere/AGENTS.md").is_file())
        self.assertFalse((self.home / ".codex").exists())

    def test_adopts_files_that_already_match(self) -> None:
        agents = self.home / ".codex/agents"
        shutil.copytree(self.development / "built/codex/agents", agents)

        self.assert_succeeds(self.install("codex"))

        self.assert_succeeds(self.live_check())

    def test_git_refuses_to_guess_an_email_in_the_live_copy(self) -> None:
        self.install("codex")

        result = self.run_command("git", "commit", "--allow-empty", "-m", "Test", cwd=self.live)

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("auto-detection is disabled", result.stderr)

    def test_installs_the_published_version_even_from_a_development_repository(self) -> None:
        self.write(self.development / "built/codex/AGENTS.md", "Not pushed\n")
        self.write(self.development / "skills/debug/SKILL.md", "Not pushed\n")

        self.assert_succeeds(self.run_command(str(self.development / "install.sh"), "codex"))

        self.assertNotIn("Not pushed", (self.home / ".codex/AGENTS.md").read_text(encoding="utf-8"))
        self.assertNotIn("Not pushed", (self.live / "skills/debug/SKILL.md").read_text(encoding="utf-8"))
        direct = self.run_command(
            "python3", str(self.development / "scripts/install.py"), "install", "codex"
        )
        self.assert_stops(direct, "Run this from the live copy")

    def test_the_write_guard_works_from_the_live_copy(self) -> None:
        self.install("claude")
        workspace = Path(self.environment["TMPDIR"]) / "case"
        workspace.mkdir()
        self.write(self.live / "evals/.assigned-workspace", str(workspace))
        agent = (self.home / ".claude/agents/skill-tester.md").read_text(encoding="utf-8")
        self.assertIn(r'python3 \"$HOME/.agents/scripts/guard-tester-writes.py\"', agent)

        expected = {
            workspace / "notes.md": 0,
            workspace / ".." / "notes.md": STOPPED,
            self.home / "notes.md": STOPPED,
        }
        for path, code in expected.items():
            with self.subTest(path=path):
                result = self.run_command(
                    "/bin/sh", "-c", 'python3 "$HOME/.agents/scripts/guard-tester-writes.py"',
                    input=json.dumps({"tool_input": {"file_path": str(path)}}),
                )
                self.assertEqual(result.returncode, code, result.stderr)
        # A running skill's temporary file must not block the next update.
        self.assert_succeeds(self.update())


class InstallStopsTests(HarnessTestCase):
    """A refused install must change nothing and leave nothing behind."""

    def assert_refused(self, reason: str, *hosts: str) -> None:
        before = self.snapshot()
        self.assert_stops(self.install(*hosts), reason)
        self.assertEqual(self.snapshot(), before)

    def test_someone_elses_instructions(self) -> None:
        for host, name in INSTRUCTION_FILES.items():
            with self.subTest(host=host):
                path = self.home / name
                self.write(path, "# Company rules\n")

                self.assert_refused(f"{path} was not made by this installer", "all")

                path.unlink()

    def test_another_skill_with_the_same_name(self) -> None:
        self.write(self.home / ".claude/skills/debug/SKILL.md", "Mine\n")

        self.assert_refused("skills/debug is another skill with the same name", "claude")

    def test_a_skill_link_that_leads_elsewhere(self) -> None:
        (self.home / ".claude/skills").mkdir(parents=True)
        (self.home / ".claude/skills/debug").symlink_to(self.home)

        self.assert_refused("skills/debug is a link to somewhere else", "claude")

    def test_linked_files_and_folders(self) -> None:
        elsewhere = self.home / "dotfiles"
        elsewhere.mkdir()
        # The linked file matches ours exactly, so only the link itself can stop this.
        shutil.copy(self.development / "built/claude/CLAUDE.md", elsewhere)
        for name in (".claude/CLAUDE.md", ".claude/agents", ".claude/skills", ".claude/settings.json"):
            with self.subTest(name=name):
                link = self.home / name
                link.parent.mkdir(exist_ok=True)
                link.symlink_to(elsewhere / "CLAUDE.md" if name.endswith("CLAUDE.md") else elsewhere)

                self.assert_refused(f"{link} is a link to somewhere else", "claude")

                link.unlink()

    def test_settings_that_cannot_be_read(self) -> None:
        for text in ("{broken", "[]", '{"permissions": []}', '{"permissions": {"ask": "all"}}'):
            with self.subTest(text=text):
                self.write(self.home / ".claude/settings.json", text)

                self.assert_refused("is not valid settings JSON", "claude")

    def test_a_live_folder_that_is_not_ours(self) -> None:
        self.write(self.live / "skills/mine/SKILL.md", "Mine\n")
        self.assert_refused("did not come from", "claude")

        shutil.rmtree(self.live)
        self.live.symlink_to(self.development)
        self.assert_refused("is a link", "claude")

    def test_missing_or_unknown_hosts(self) -> None:
        self.assert_refused("Name at least one host")
        for argument in ("cursor", "--help"):
            self.assert_refused(f"Unknown host: {argument}", "claude", argument)

    def test_host_folders_that_cannot_be_changed(self) -> None:
        locked = self.home / ".codex"
        locked.mkdir(mode=0o500)
        self.assert_refused(f"{locked} cannot be changed by this user", "all")
        locked.chmod(0o700)

        for name in (".claude/agents", ".claude/skills"):
            with self.subTest(name=name):
                self.write(self.home / name, "A file, not a folder\n")
                self.assert_refused(f"{self.home / name} is in the way and is not a folder", "claude")
                (self.home / name).unlink()

    def test_missing_command_line_tools(self) -> None:
        fake_tools = Path(self.environment["TMPDIR"]) / "bin"
        self.write(fake_tools / "xcode-select", "#!/bin/sh\nexit 2\n")
        (fake_tools / "xcode-select").chmod(0o755)
        self.environment["PATH"] = f"{fake_tools}:{APPLE_PATH}"

        self.assert_refused("xcode-select --install", "claude")

    def test_edits_or_commits_in_an_existing_live_copy(self) -> None:
        self.assert_succeeds(self.install("claude"))
        built = self.live / "built/codex/AGENTS.md"
        original = built.read_text(encoding="utf-8")
        self.write(built, "Edited live\n")
        self.assert_refused("has edits that GitHub does not have", "codex")

        self.write(built, original)
        self.git("switch", "-q", "-c", "trial", repository=self.live)
        self.assert_refused("is on 'trial', not on main", "codex")

    def test_a_host_folder_that_moved(self) -> None:
        self.assert_succeeds(self.install("codex"))
        self.environment["CODEX_HOME"] = str(self.home / "elsewhere")
        self.assert_refused("codex is installed in", "codex")

        # Moving the folder itself is fine, because nothing is left at the old place.
        (self.home / ".codex").rename(self.home / "elsewhere")
        self.assert_succeeds(self.install("codex"))
        self.assert_succeeds(self.live_check())

    def test_every_problem_is_listed_at_once(self) -> None:
        self.write(self.home / ".claude/CLAUDE.md", "Mine\n")
        self.write(self.home / ".codex/AGENTS.md", "Mine\n")

        result = self.install("all")

        self.assertIn(".claude/CLAUDE.md", result.stderr)
        self.assertIn(".codex/AGENTS.md", result.stderr)


class ApplyPlanTests(TestCase):
    """Call apply_plan directly, because a run cannot be paused between planning and writing."""

    def test_keeps_a_file_that_changed_after_planning(self) -> None:
        installer = run_path(str(INSTALLER))
        path = Path(self.enterContext(TemporaryDirectory())) / "AGENTS.md"
        for case, seen in {"edited": b"Old version\n", "created": None}.items():
            with self.subTest(case=case):
                path.write_bytes(b"Mine\n")
                plan = installer["HostPlan"](
                    path.parent, write={path: b"New version\n"}, seen={path: seen}
                )

                with self.assertRaisesRegex(installer["InstallError"], "changed during the install"):
                    installer["apply_plan"](plan)

                self.assertEqual(path.read_bytes(), b"Mine\n")


class AfterPlanningTestCase(TestCase):
    """Call plan_host and install directly, because a run cannot be paused between them."""

    def setUp(self) -> None:
        self.home = Path(self.enterContext(TemporaryDirectory())).resolve()
        # Set only HOME, so a variable such as CODEX_HOME cannot lead to the real host folders.
        self.enterContext(patch.dict(os.environ, {"HOME": str(self.home)}, clear=True))
        self.installer = run_path(str(INSTALLER))


class RetiredAfterPlanningTests(AfterPlanningTestCase):
    def plan_retired_file(self) -> tuple[Path, dict, object]:
        """Return an unedited file that the plan will remove, with its record and plan."""
        agent = self.home / ".codex/agents/retired.toml"
        agent.parent.mkdir(parents=True)
        agent.write_bytes(b"Published\n")
        files = {str(agent): [hashlib.sha256(b"Published\n").hexdigest()]}
        record = {"codex": self.installer["HostRecord"](str(self.home / ".codex"), files=files)}
        return agent, record, self.plan("codex", record, agent)

    def plan_retired_link(self) -> tuple[Path, dict, object]:
        """Return an unchanged skill link that the plan will remove, with its record and plan."""
        link = self.home / ".claude/skills/retired"
        published = self.home / ".agents/skills/retired"
        link.parent.mkdir(parents=True)
        link.symlink_to(published)
        links = {str(link): str(published)}
        record = {"claude": self.installer["HostRecord"](str(self.home / ".claude"), links=links)}
        return link, record, self.plan("claude", record, link)

    def plan(self, host: str, record: dict, retired: Path) -> object:
        plan = self.installer["plan_host"](host, record[host])
        self.assertEqual(plan.problems, [])
        self.assertIn(retired, plan.remove)
        return plan

    def assert_install_stops(self, host: str, plan: object, record: dict, changed: Path) -> None:
        reason = re.escape(f"{changed} changed during the install")
        with self.assertRaisesRegex(self.installer["InstallError"], reason):
            self.installer["install"]({host: plan}, record)

    def test_keeps_a_retired_file_that_was_edited(self) -> None:
        agent, record, plan = self.plan_retired_file()

        agent.write_bytes(b"Mine\n")

        self.assert_install_stops("codex", plan, record, agent)
        self.assertEqual(agent.read_bytes(), b"Mine\n")
        # The saved record must still know the file, so that the next run keeps it too.
        saved = self.installer["load_record"]()
        next_plan = self.installer["plan_host"]("codex", saved["codex"])
        self.assertEqual(
            next_plan.problems, [f"{agent} is no longer in the harness, but it was edited by hand"]
        )

    def test_keeps_a_retired_file_that_was_edited_while_others_were_written(self) -> None:
        agent, record, plan = self.plan_retired_file()
        replace = os.replace

        def replace_then_edit(source: str, destination: Path) -> None:
            replace(source, destination)
            if destination in plan.write:
                agent.write_bytes(b"Mine\n")

        with patch("os.replace", replace_then_edit):
            self.assert_install_stops("codex", plan, record, agent)

        self.assertEqual(agent.read_bytes(), b"Mine\n")

    def test_keeps_a_link_that_replaced_a_retired_file(self) -> None:
        agent, record, plan = self.plan_retired_file()
        # The content still matches, so only the link itself shows the change.
        moved = agent.rename(self.home / "mine.toml")
        agent.symlink_to(moved)

        self.assert_install_stops("codex", plan, record, agent)
        self.assertEqual(os.readlink(agent), str(moved))

    def test_keeps_a_retired_skill_link_that_was_changed(self) -> None:
        link, record, plan = self.plan_retired_link()
        mine = self.home / "my-skills/retired"

        link.unlink()
        link.symlink_to(mine)

        self.assert_install_stops("claude", plan, record, link)
        self.assertEqual(os.readlink(link), str(mine))

    def test_keeps_a_file_that_replaced_a_retired_skill_link(self) -> None:
        link, record, plan = self.plan_retired_link()

        link.unlink()
        link.write_bytes(b"Mine\n")

        self.assert_install_stops("claude", plan, record, link)
        self.assertEqual(link.read_bytes(), b"Mine\n")


class LinkedAfterPlanningTests(AfterPlanningTestCase):
    """A link that appears after planning stops the install, and nothing behind it changes."""

    def setUp(self) -> None:
        super().setUp()
        self.mine = self.home / "mine"

    def plan_update(
        self, host: str, files: dict[Path, bytes], links: dict[Path, Path] | None = None
    ) -> tuple[dict, object]:
        """Return the record of an earlier install that made these paths, and a plan to update it."""
        links = links or {}
        for path, content in files.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        for path, target in links.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.symlink_to(target)
        entry = self.installer["HostRecord"](
            str(self.home / f".{host}"),
            files={str(path): [hashlib.sha256(content).hexdigest()] for path, content in files.items()},
            links={str(path): str(target) for path, target in links.items()},
        )
        plan = self.installer["plan_host"](host, entry)
        self.assertEqual(plan.problems, [])
        return {host: entry}, plan

    def plan_skills_update(self) -> tuple[Path, dict, object]:
        """Return the skills folder, with a plan that adds skill links and removes a retired one."""
        skills = self.home / ".claude/skills"
        retired = {skills / "retired": self.home / ".agents/skills/retired"}
        record, plan = self.plan_update("claude", {}, retired)
        self.assertTrue(plan.link)
        self.assertEqual(list(plan.remove), list(retired))
        return skills, record, plan

    def contents(self) -> dict[Path, bytes | str | None]:
        """Return everything in the user's own file or folder."""
        found: dict[Path, bytes | str | None] = {}
        for path in [self.mine, *self.mine.rglob("*")]:
            if path.is_symlink():
                found[path] = os.readlink(path)
            else:
                found[path] = path.read_bytes() if path.is_file() else None
        return found

    def replace_with_link(self, path: Path) -> None:
        """Move a file or folder to the user's own place, and leave a link to it."""
        path.rename(self.mine)
        path.symlink_to(self.mine)
        self.before = self.contents()

    def assert_install_names(self, link: Path, host: str, record: dict, plan: object) -> None:
        with self.assertRaises(self.installer["InstallError"]) as stopped:
            self.installer["install"]({host: plan}, record)
        self.assertEqual(str(stopped.exception), f"{link} is a link to somewhere else")

    def assert_link_is_kept(self, link: Path, host: str, record: dict, plan: object) -> None:
        self.assert_install_names(link, host, record, plan)
        self.assertEqual(os.readlink(link), str(self.mine))
        self.assertEqual(self.contents(), self.before)

    def test_instructions_linked_to_identical_content(self) -> None:
        instructions = self.home / ".codex/AGENTS.md"
        record, plan = self.plan_update("codex", {instructions: b"Old version\n"})
        self.assertIn(instructions, plan.write)

        self.replace_with_link(instructions)

        self.assert_link_is_kept(instructions, "codex", record, plan)

    def test_settings_linked_to_identical_content(self) -> None:
        settings = self.home / ".claude/settings.json"
        settings.parent.mkdir()
        settings.write_bytes(b"{}")
        record, plan = self.plan_update("claude", {})
        self.assertIn(settings, plan.write)

        self.replace_with_link(settings)

        self.assert_link_is_kept(settings, "claude", record, plan)

    def test_a_broken_link_where_nothing_was(self) -> None:
        instructions = self.home / ".codex/AGENTS.md"
        instructions.parent.mkdir()
        record, plan = self.plan_update("codex", {})

        instructions.symlink_to(self.mine)

        self.assert_install_names(instructions, "codex", record, plan)
        self.assertEqual(os.readlink(instructions), str(self.mine))
        self.assertFalse(self.mine.exists())

    def test_a_linked_folder_with_an_agent_to_update(self) -> None:
        agent = self.home / ".codex/agents/code-reviewer.toml"
        record, plan = self.plan_update("codex", {agent: b"Old version\n"})
        self.assertIn(agent, plan.write)

        self.replace_with_link(agent.parent)

        self.assert_link_is_kept(agent.parent, "codex", record, plan)

    def test_a_linked_folder_with_an_agent_to_remove(self) -> None:
        agent = self.home / ".codex/agents/retired.toml"
        record, plan = self.plan_update("codex", {agent: b"Published\n"})
        self.assertIn(agent, plan.remove)
        # A write would stop first and hide a missing check before the removal.
        plan.write.clear()

        self.replace_with_link(agent.parent)

        self.assert_link_is_kept(agent.parent, "codex", record, plan)

    def test_a_linked_host_folder(self) -> None:
        agent = self.home / ".codex/agents/retired.toml"
        record, plan = self.plan_update("codex", {agent: b"Published\n"})
        self.assertIn(agent, plan.remove)
        plan.write.clear()

        self.replace_with_link(self.home / ".codex")

        self.assert_link_is_kept(self.home / ".codex", "codex", record, plan)

    def test_a_linked_skills_folder_with_links_to_add(self) -> None:
        skills, record, plan = self.plan_skills_update()
        plan.remove.clear()

        self.replace_with_link(skills)

        self.assert_link_is_kept(skills, "claude", record, plan)

    def test_a_linked_skills_folder_with_a_link_to_remove(self) -> None:
        skills, record, plan = self.plan_skills_update()
        # Adding a link would stop first and hide a missing check before the removal.
        plan.link.clear()

        self.replace_with_link(skills)

        self.assert_link_is_kept(skills, "claude", record, plan)

    def assert_folder_linked_after_a_write_is_kept(self, position: int) -> None:
        """Link the agents folder right after the planned write at this position."""
        agent = self.home / ".codex/agents/retired.toml"
        record, plan = self.plan_update("codex", {agent: b"Published\n"})
        self.assertIn(agent, plan.remove)
        last_write_before_link = list(plan.write)[position]
        replace = os.replace

        def replace_then_link(source: str, destination: Path) -> None:
            replace(source, destination)
            if destination == last_write_before_link:
                self.replace_with_link(agent.parent)

        with patch("os.replace", replace_then_link):
            self.assert_link_is_kept(agent.parent, "codex", record, plan)

    def test_a_folder_linked_between_two_writes(self) -> None:
        self.assert_folder_linked_after_a_write_is_kept(0)

    def test_a_folder_linked_between_the_last_write_and_a_removal(self) -> None:
        self.assert_folder_linked_after_a_write_is_kept(-1)

    def test_a_folder_linked_between_two_removals(self) -> None:
        agents = self.home / ".codex/agents"
        retired = {agents / "first.toml": b"Published\n", agents / "second.toml": b"Published\n"}
        record, plan = self.plan_update("codex", retired)
        plan.write.clear()
        first, _ = plan.remove
        unlink = Path.unlink

        def unlink_then_link(path: Path) -> None:
            unlink(path)
            if path == first:
                self.replace_with_link(agents)

        with patch.object(Path, "unlink", unlink_then_link):
            self.assert_link_is_kept(agents, "codex", record, plan)

    def test_a_folder_linked_between_two_new_skill_links(self) -> None:
        skills, record, plan = self.plan_skills_update()
        plan.remove.clear()
        first, *others = plan.link
        self.assertTrue(others)
        symlink_to = Path.symlink_to

        def add_then_link(path: Path, target: Path) -> None:
            symlink_to(path, target)
            if path == first:
                self.replace_with_link(skills)

        with patch.object(Path, "symlink_to", add_then_link):
            self.assert_link_is_kept(skills, "claude", record, plan)


class UpdateTests(HarnessTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.assert_succeeds(self.install("all"))

    def live_version(self) -> str:
        return self.git("rev-parse", "HEAD", repository=self.live)

    def change_everything(self, text: str) -> None:
        """Change one skill, one instruction file, and one agent."""
        for name in (
            "skills/debug/SKILL.md", "built/codex/AGENTS.md", "built/copilot/agents/skill-tester.agent.md",
        ):
            path = self.development / name
            path.write_text(path.read_text(encoding="utf-8") + f"{text}\n", encoding="utf-8")

    def assert_update_blocked(self, reason: str) -> None:
        version = self.live_version()
        before = self.snapshot()
        self.assert_stops(self.update(), reason)
        self.assertEqual(self.live_version(), version)
        self.assertEqual(self.snapshot(), before)

    def test_a_push_reaches_the_live_copy_and_the_hosts_only_after_an_update(self) -> None:
        installed = (
            self.home / ".claude/skills/debug/SKILL.md",
            self.home / ".codex/AGENTS.md",
            self.home / ".copilot/agents/skill-tester.agent.md",
        )
        before = self.snapshot()
        self.change_everything("Second version")
        self.assertEqual(self.snapshot(), before)
        self.publish("Second version")
        self.assertEqual(self.snapshot(), before)

        self.assert_succeeds(self.update())

        for path in installed:
            self.assertIn("Second version", path.read_text(encoding="utf-8"), path)
        self.assert_succeeds(self.live_check())

    def test_new_and_retired_skills_and_agents(self) -> None:
        shutil.copytree(self.development / "skills/debug", self.development / "skills/fresh")
        shutil.rmtree(self.development / "skills/caveman")
        self.write(self.live / "skills/caveman/.DS_Store", "Left by Finder\n")
        for path in (self.development / "built").rglob("skill-tester.*"):
            path.unlink()
        mine = self.home / ".claude/skills/mine/SKILL.md"
        self.write(mine, "Mine\n")
        self.publish("Swap a skill")

        self.assert_succeeds(self.update())

        self.assertTrue((self.home / ".claude/skills/fresh/SKILL.md").is_file())
        self.assertFalse(os.path.lexists(self.home / ".claude/skills/caveman"))
        self.assertFalse((self.home / ".codex/agents/skill-tester.toml").exists())
        self.assertTrue(mine.is_file())

    def test_retiring_a_skill_keeps_a_link_that_the_user_changed(self) -> None:
        mine = self.home / "my-skills/caveman"
        self.write(mine / "SKILL.md", "Mine\n")
        link = self.home / ".claude/skills/caveman"
        link.unlink()
        link.symlink_to(mine)
        shutil.rmtree(self.development / "skills/caveman")
        self.publish("Retire a skill")

        self.assert_succeeds(self.update())

        self.assertTrue(link.is_symlink())
        self.assertEqual(os.readlink(link), str(mine))

    def test_an_update_with_nothing_new(self) -> None:
        self.assert_succeeds(self.update())

    def test_edits_in_the_live_copy(self) -> None:
        self.publish_second_version()
        for name in ("CODING-STANDARDS.md", "evals/cases/new.request.txt"):
            with self.subTest(name=name):
                self.write(self.live / name, "Edited live\n")

                self.assert_update_blocked(name)

                self.git("stash", "-u", "-q", repository=self.with_identity(self.live))

    def test_commits_in_the_live_copy(self) -> None:
        self.publish_second_version()
        self.with_identity(self.live)
        self.git("commit", "-q", "--allow-empty", "-m", "Made in the live copy", repository=self.live)

        self.assert_update_blocked("Made in the live copy")

    def test_a_replaced_history_has_a_way_out(self) -> None:
        self.change_everything("Second version")
        self.git("commit", "-q", "-a", "--amend", "-m", "Rewritten")
        self.git("push", "-q", "--force", "origin", "main")
        self.assert_update_blocked(f"git -C {self.live} reset --keep origin/main")

        self.git("reset", "--keep", "origin/main", repository=self.live)
        self.assert_succeeds(self.update())
        self.assert_succeeds(self.live_check())

    def test_a_blocked_update_leaves_everything_on_the_old_version(self) -> None:
        self.write(self.home / ".codex/AGENTS.md", "Edited by hand\n")
        self.publish_second_version()

        self.assert_update_blocked("AGENTS.md was edited by hand")

        self.assertNotIn(
            "Second version", (self.live / "skills/debug/SKILL.md").read_text(encoding="utf-8")
        )

    def test_an_edited_agent_is_kept_when_the_harness_retires_it(self) -> None:
        agent = self.home / ".codex/agents/skill-tester.toml"
        self.write(agent, "Edited by hand\n")
        (self.development / "built/codex/agents/skill-tester.toml").unlink()
        self.publish("Retire an agent")

        self.assert_update_blocked("no longer in the harness, but it was edited by hand")

    def test_a_linked_folder_is_kept_when_the_harness_retires_every_agent_in_it(self) -> None:
        agents = self.home / ".codex/agents"
        mine = self.home / "dotfiles"
        agents.rename(mine)
        agents.symlink_to(mine)
        self.write(mine / "mine.toml", "Mine\n")
        shutil.rmtree(self.development / "built/codex/agents")
        self.publish("Retire every Codex agent")

        self.assert_update_blocked(f"{agents} is a link to somewhere else")

    def test_a_linked_agent_is_kept_when_the_harness_retires_it(self) -> None:
        agent = self.home / ".codex/agents/skill-tester.toml"
        # The content still matches, so only the link itself can stop this.
        mine = agent.rename(self.home / "mine.toml")
        agent.symlink_to(mine)
        (self.development / "built/codex/agents/skill-tester.toml").unlink()
        self.publish("Retire an agent")

        self.assert_update_blocked(f"{agent} is a link to somewhere else")

    def test_finishes_after_a_write_failed_partway(self) -> None:
        self.publish_second_version()
        # A locked file passes the checks and then fails when it is replaced.
        locked = self.home / ".copilot/agents/skill-tester.agent.md"
        self.assert_succeeds(self.run_command("chflags", "uchg", str(locked)))
        self.addCleanup(self.run_command, "chflags", "nouchg", str(locked))
        result = self.update()
        self.assert_stops(result, "Stopped partway")
        self.assertIn("Second version", (self.home / ".codex/AGENTS.md").read_text(encoding="utf-8"))

        # A third version arrives before the user gets back to it.
        self.assert_succeeds(self.run_command("chflags", "nouchg", str(locked)))
        self.change_everything("Third version")
        self.publish("Third version")
        self.assert_succeeds(self.update())

        for name in (".codex/AGENTS.md", ".copilot/agents/skill-tester.agent.md"):
            self.assertIn("Third version", (self.home / name).read_text(encoding="utf-8"))
        self.assert_succeeds(self.live_check())

    def test_the_live_check_names_a_changed_file(self) -> None:
        self.write(self.home / ".codex/AGENTS.md", "Edited by hand\n")
        self.write(self.home / ".copilot/skills/debug/SKILL.md", "A local copy\n")
        self.write(self.home / ".claude/skills/mine/SKILL.md", "Not a shared skill\n")

        result = self.live_check()

        self.assertEqual(result.returncode, 1)
        self.assertIn("AGENTS.md was edited by hand", result.stdout)
        self.assertIn(".copilot/skills/debug can hide the shared skill", result.stdout)
        self.assertIn("OK       claude", result.stdout)

    def test_an_update_before_any_install(self) -> None:
        (self.live / ".installed.json").unlink()

        self.assert_stops(self.update(), "There is no installed harness")

    def publish_second_version(self) -> None:
        self.change_everything("Second version")
        self.publish("Second version")

    def with_identity(self, repository: Path) -> Path:
        self.git("config", "user.name", "Test", repository=repository)
        self.git("config", "user.email", "test@example.invalid", repository=repository)
        return repository
