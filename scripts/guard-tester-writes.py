"""Let skill-tester write only inside the folder assigned to the current test.

Claude Code runs this before each Write or Edit by the tester and passes the
planned call as JSON. Exit code 2 blocks the call. Any doubt blocks it.
"""

import json
import sys
import tempfile
from pathlib import Path


# Before a test that writes files, the main agent puts the folder's path here.
ASSIGNMENT = Path(__file__).resolve().parent.parent / "evals" / ".assigned-workspace"


def assigned_workspace() -> Path:
    """Return the current test folder after checking that it is temporary."""
    if not ASSIGNMENT.is_file():
        raise ValueError("no test folder is assigned")

    folder = Path(ASSIGNMENT.read_text(encoding="utf-8").strip())
    if not folder.is_absolute() or not folder.is_dir():
        raise ValueError("the assigned test folder is not an existing absolute path")

    workspace = folder.resolve()
    temporary_roots = {Path("/tmp").resolve(), Path(tempfile.gettempdir()).resolve()}
    if temporary_roots.isdisjoint(workspace.parents):
        raise ValueError("the assigned test folder is not a temporary folder")
    return workspace


def main() -> int:
    try:
        planned_call = json.load(sys.stdin)
        # Resolving follows links and "..", so neither can lead outside.
        target = Path(planned_call["tool_input"]["file_path"]).resolve()
        workspace = assigned_workspace()
        if workspace not in target.parents:
            raise ValueError(f"{target} is outside {workspace}")
    except Exception as error:  # An unexpected error must block the write.
        print(f"Write blocked: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
