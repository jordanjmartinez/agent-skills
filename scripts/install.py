"""Set up Claude Code, Codex, and Copilot CLI from this copy of the harness.

install.sh and update.sh run this script. It has four modes:

  verify   Check that the live copy holds only what GitHub has.
  plan     Check that an install would succeed. Writes nothing.
  install  Verify and plan, then write. Writes nothing if any check fails.
  check    Report installed files that no longer match the live copy.

The live copy is always ~/.agents. `plan` can run from a new version in a
temporary folder. The other modes run only from the live copy, so an unpushed
edit in a development repository cannot reach a host.

The script changes only files it made before, which it knows from a local
record in the live copy. Anything else in the way stops the whole install.

It must run on the Python 3.9 in Apple's Command Line Tools, so it uses only
the standard library and avoids newer syntax.
"""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union


ROOT = Path(__file__).resolve().parent.parent
HOSTS = ("claude", "codex", "copilot")
# Host name: (variable that overrides its folder, default folder in the home folder)
HOST_FOLDERS = {
    "claude": ("CLAUDE_CONFIG_DIR", ".claude"),
    "codex": ("CODEX_HOME", ".codex"),
    "copilot": ("COPILOT_HOME", ".copilot"),
}
LIVE = Path.home() / ".agents"
RECORD = LIVE / ".installed.json"


class InstallError(Exception):
    """A problem to show to the user without a traceback."""


@dataclass
class HostRecord:
    """What an earlier install made for one host."""

    # The host's folder, which a variable such as CODEX_HOME can change.
    folder: str = ""
    # Path: digests the file may have. There are two while an install is running.
    files: Dict[str, List[str]] = field(default_factory=dict)
    # Path of each skill link: the folder it points to.
    links: Dict[str, str] = field(default_factory=dict)


@dataclass
class HostPlan:
    """What one host needs, and everything that stops it."""

    # The host's folder, so that applying the plan can check for links again.
    folder: Path
    write: Dict[Path, bytes] = field(default_factory=dict)
    # The content seen while planning, or None for a missing file.
    seen: Dict[Path, Optional[bytes]] = field(default_factory=dict)
    link: Dict[Path, Path] = field(default_factory=dict)
    # Each retired path, with the file content or link target seen while planning.
    remove: Dict[Path, Union[bytes, str]] = field(default_factory=dict)
    # Everything this host should have afterward, for the record.
    files: Dict[Path, bytes] = field(default_factory=dict)
    links: Dict[Path, Path] = field(default_factory=dict)
    problems: List[str] = field(default_factory=list)


def digest(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def host_folder(host: str) -> Path:
    variable, default = HOST_FOLDERS[host]
    return Path(os.environ.get(variable) or Path.home() / default)


def load_record() -> Dict[str, HostRecord]:
    try:
        saved = json.loads(RECORD.read_text(encoding="utf-8"))
        return {
            host: HostRecord(entry["folder"], dict(entry["files"]), dict(entry["links"]))
            for host, entry in saved["hosts"].items()
        }
    except FileNotFoundError:
        return {}
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        raise InstallError(f"Cannot read the install record {RECORD}: {error}") from error


def save_record(record: Dict[str, HostRecord]) -> None:
    hosts = {
        host: {"folder": entry.folder, "files": entry.files, "links": entry.links}
        for host, entry in sorted(record.items())
    }
    text = json.dumps({"hosts": hosts}, indent=2, sort_keys=True) + "\n"
    replace_file(RECORD, text.encode("utf-8"))


def replace_file(path: Path, content: bytes) -> None:
    """Swap in new content in one step, keeping an existing file's permissions."""
    mode = path.stat().st_mode & 0o777 if path.exists() else 0o600
    path.parent.mkdir(parents=True, exist_ok=True)
    staged = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    try:
        with staged:
            staged.write(content)
        os.chmod(staged.name, mode)
        os.replace(staged.name, path)
    except OSError:
        os.unlink(staged.name)
        raise


def run_git(*arguments: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(LIVE), *arguments], capture_output=True, text=True, check=False
    )
    if result.returncode != 0:
        raise InstallError(f"Git could not read {LIVE}: {result.stderr.strip()}")
    return result.stdout.rstrip()


def verify_live_copy() -> None:
    """Stop if the live copy holds anything that GitHub does not have."""
    branch = run_git("rev-parse", "--abbrev-ref", "HEAD")
    if branch != "main":
        raise InstallError(
            f"Stopped. {LIVE} is on {branch!r}, not on main.\n"
            f"Run this, then try again:\n  git -C {LIVE} switch main"
        )
    edits = run_git("status", "--porcelain")
    if edits:
        raise InstallError(
            f"Stopped. {LIVE} has edits that GitHub does not have:\n{edits}\n"
            f"Move these files out of {LIVE}, or undo the edits, then try again.\n"
            "To keep a change for good, make it in a development repository. See README.md."
        )
    commits = run_git("log", "--oneline", "origin/main..HEAD")
    if commits:
        raise InstallError(
            f"Stopped. {LIVE} has commits that GitHub does not have:\n{commits}\n"
            "If you made them, move them to a development repository first.\n"
            "If you did not, the published history was replaced. To accept it, run this,\n"
            f"then try again:\n  git -C {LIVE} reset --keep origin/main"
        )


def blocking_link(path: Path, folder: Path) -> Optional[Path]:
    """Return the first link at or between the host folder and the path."""
    for part in [path, *path.parents]:
        if part.is_symlink():
            return part
        if part == folder:
            break
    return None


def stop_at_link(path: Path, folder: Path) -> None:
    """Raise an error that names the first link at or between the host folder and the path."""
    linked = blocking_link(path, folder)
    if linked is not None:
        raise InstallError(f"{linked} is a link to somewhere else")


def read_existing(path: Path, folder: Path) -> Optional[bytes]:
    """Return a regular file's content, or None when nothing is there."""
    stop_at_link(path, folder)
    if not path.exists():
        return None
    if not path.is_file():
        raise InstallError(f"{path} is in the way and is not a file")
    return path.read_bytes()


def read_retired(path: Path) -> Union[bytes, str, None]:
    """Return a link's target, a file's content, or None for anything else."""
    if path.is_symlink():
        return os.readlink(path)
    return path.read_bytes() if path.is_file() else None


def unwritable_parent(path: Path) -> Optional[str]:
    """Explain why the path cannot be created, replaced, or removed, if it cannot."""
    parent = path.parent
    while not os.path.lexists(parent):
        parent = parent.parent
    if not parent.is_dir():
        return f"{parent} is in the way and is not a folder"
    if not os.access(parent, os.W_OK | os.X_OK):
        return f"{parent} cannot be changed by this user"
    return None


def plan_files(plan: HostPlan, host: str, folder: Path, record: HostRecord) -> None:
    source = ROOT / "built" / host
    for built_file in sorted(source.rglob("*")):
        if built_file.is_file():
            plan.files[folder / built_file.relative_to(source)] = built_file.read_bytes()
    if not plan.files:
        raise InstallError(f"This copy has no built files for {host}")

    for path, wanted in plan.files.items():
        try:
            current = read_existing(path, folder)
        except InstallError as error:
            plan.problems.append(str(error))
            continue
        if current == wanted:
            continue
        if current is not None and digest(current) not in record.files.get(str(path), []):
            made_before = str(path) in record.files
            reason = "was edited by hand" if made_before else "was not made by this installer"
            plan.problems.append(f"{path} {reason}")
            continue
        plan.write[path] = wanted
        plan.seen[path] = current

    for name, digests in record.files.items():
        path = Path(name)
        if path in plan.files or not os.path.lexists(name):
            continue
        # Read once, so the content checked here is the content compared before removal.
        try:
            current = read_existing(path, folder)
        except InstallError as error:
            plan.problems.append(str(error))
            continue
        if current is None or digest(current) not in digests:
            plan.problems.append(f"{path} is no longer in the harness, but it was edited by hand")
            continue
        plan.remove[path] = current


def plan_skill_links(plan: HostPlan, folder: Path, record: HostRecord) -> None:
    """Claude Code finds shared skills only through links in its own folder."""
    links_folder = folder / "skills"
    for skill in sorted((ROOT / "skills").iterdir()):
        # Git leaves a retired skill's folder behind when an ignored file is in it.
        if (skill / "SKILL.md").is_file():
            plan.links[links_folder / skill.name] = LIVE / "skills" / skill.name

    linked = blocking_link(links_folder, folder)
    if linked is not None:
        plan.problems.append(f"{linked} is a link to somewhere else")
        return
    for path, target in plan.links.items():
        if not os.path.lexists(path):
            plan.link[path] = target
        elif not path.is_symlink():
            plan.problems.append(f"{path} is another skill with the same name")
        elif os.readlink(path) != str(target):
            plan.problems.append(f"{path} is a link to somewhere else")

    for name, target_name in record.links.items():
        path = Path(name)
        still_ours = path.is_symlink() and os.readlink(name) == target_name
        if path not in plan.links and still_ours:
            plan.remove[path] = target_name


def add_missing_rules(settings: Any, wanted: Dict[str, List[str]]) -> bool:
    """Add permission rules in place. Return whether anything changed."""
    if not isinstance(settings, dict):
        raise ValueError("expected an object")
    permissions = settings.setdefault("permissions", {})
    if not isinstance(permissions, dict):
        raise ValueError("'permissions' is not an object")

    changed = False
    for kind, rules in wanted.items():
        current = permissions.setdefault(kind, [])
        if not isinstance(current, list):
            raise ValueError(f"'permissions.{kind}' is not a list")
        missing = [rule for rule in rules if rule not in current]
        current.extend(missing)
        changed = changed or bool(missing)
    return changed


def plan_claude_settings(plan: HostPlan, folder: Path) -> None:
    """Add our permission rules and keep every other setting. Never remove a rule."""
    path = folder / "settings.json"
    source = json.loads((ROOT / "settings" / "claude.json").read_text(encoding="utf-8"))
    try:
        current = read_existing(path, folder)
        settings = json.loads(current.decode("utf-8")) if current is not None else {}
        changed = add_missing_rules(settings, source["permissions"])
    except InstallError as error:
        plan.problems.append(str(error))
        return
    except ValueError as error:
        plan.problems.append(f"{path} is not valid settings JSON: {error}")
        return
    if changed:
        text = json.dumps(settings, indent=2, ensure_ascii=False) + "\n"
        plan.write[path] = text.encode("utf-8")
        plan.seen[path] = current


def plan_host(host: str, record: HostRecord) -> HostPlan:
    folder = host_folder(host)
    plan = HostPlan(folder)
    if record.folder and record.folder != str(folder):
        if os.path.lexists(record.folder):
            plan.problems.append(
                f"{host} is installed in {record.folder}, but {HOST_FOLDERS[host][0]} "
                f"now points to {folder}. Set it back to update that install"
            )
            return plan
        # The old folder is gone, so nothing recorded there still applies.
        record = HostRecord()

    plan_files(plan, host, folder, record)
    if host == "claude":
        plan_skill_links(plan, folder, record)
        plan_claude_settings(plan, folder)

    blocked = {unwritable_parent(path) for path in [*plan.write, *plan.link, *plan.remove]}
    plan.problems += sorted(reason for reason in blocked if reason)
    return plan


def apply_plan(plan: HostPlan) -> None:
    """Make each planned change, checking for links again just before each one."""
    for path, content in plan.write.items():
        if read_existing(path, plan.folder) != plan.seen[path]:
            raise InstallError(f"{path} changed during the install")
        replace_file(path, content)
    for path, target in plan.link.items():
        stop_at_link(path, plan.folder)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.symlink_to(target)
    for path, seen in plan.remove.items():
        # Only the folders above, because a retired skill link is itself a link.
        stop_at_link(path.parent, plan.folder)
        if read_retired(path) != seen:
            raise InstallError(f"{path} changed during the install")
        path.unlink()


def install(plans: Dict[str, HostPlan], record: Dict[str, HostRecord]) -> None:
    """Apply every plan, keeping the record usable if a write fails partway."""
    for host, plan in plans.items():
        entry = record.setdefault(host, HostRecord())
        entry.folder = str(host_folder(host))
        for path, content in plan.files.items():
            digests = entry.files.setdefault(str(path), [])
            if digest(content) not in digests:
                digests.append(digest(content))
        entry.links.update({str(path): str(target) for path, target in plan.links.items()})
    save_record(record)

    for plan in plans.values():
        apply_plan(plan)

    for host, plan in plans.items():
        record[host] = HostRecord(
            folder=str(host_folder(host)),
            files={str(path): [digest(content)] for path, content in plan.files.items()},
            links={str(path): str(target) for path, target in plan.links.items()},
        )
    save_record(record)


def hiding_skill_copies(host: str) -> List[Path]:
    """Return the host's own skills that can hide a shared one with the same name."""
    own_skills = host_folder(host) / "skills"
    shared_names = [path.parent.name for path in sorted((ROOT / "skills").glob("*/SKILL.md"))]
    return [own_skills / name for name in shared_names if (own_skills / name).is_dir()]


def report_check(plans: Dict[str, HostPlan]) -> int:
    failed = False
    for host, plan in plans.items():
        findings = list(plan.problems)
        findings += [f"{path} is missing or out of date" for path in [*plan.write, *plan.link]]
        findings += [f"{path} is no longer in the harness" for path in plan.remove]
        if host != "claude":  # Claude's own folder is where the shared links belong.
            findings += [f"{path} can hide the shared skill" for path in hiding_skill_copies(host)]
        print(f"{'PROBLEM' if findings else 'OK':<8} {host}")
        for finding in findings:
            print(f"         - {finding}")
        failed = failed or bool(findings)
    return 1 if failed else 0


def choose_hosts(requested: List[str], record: Dict[str, HostRecord]) -> Tuple[str, ...]:
    unknown = sorted(set(requested) - {*HOSTS, "all"})
    if unknown:
        raise InstallError(f"Unknown host: {', '.join(unknown)}. Use {', '.join(HOSTS)}, or all")
    if "all" in requested:
        return HOSTS
    chosen = tuple(host for host in HOSTS if host in (requested or record))
    if not chosen:
        raise InstallError(f"Name at least one host: {', '.join(HOSTS)}, or all")
    return chosen


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("mode", choices=("verify", "plan", "install", "check"))
    parser.add_argument("hosts", nargs="*", help="claude, codex, copilot, or all")
    args = parser.parse_args()

    try:
        if args.mode != "plan" and ROOT != LIVE.resolve():
            raise InstallError(f"Run this from the live copy: {LIVE}/scripts/install.py")
        if args.mode in ("verify", "install"):
            verify_live_copy()
        if args.mode == "verify":
            return 0
        record = load_record()
        hosts = choose_hosts(args.hosts, record)
        plans = {host: plan_host(host, record.get(host, HostRecord())) for host in hosts}
        if args.mode == "check":
            return report_check(plans)

        problems = [problem for plan in plans.values() for problem in plan.problems]
        if problems:
            details = "\n".join(f"  - {problem}" for problem in problems)
            raise InstallError(
                f"Stopped. No host files were changed.\n{details}\n"
                "Move or fix each one, then run the same command again."
            )
        if args.mode == "install":
            try:
                install(plans, record)
            except (InstallError, OSError) as error:
                raise InstallError(
                    f"Stopped partway: {error}\n"
                    "Fix this, then run the same command again to finish."
                ) from error
            for host, plan in plans.items():
                changes = len(plan.write) + len(plan.link) + len(plan.remove)
                print(f"{host}: {changes} changed" if changes else f"{host}: already up to date")
        return 0
    except (InstallError, OSError) as error:
        print(error, file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
