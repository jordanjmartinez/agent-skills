#!/bin/bash
# Update ~/.agents from GitHub, then refresh the hosts installed on this Mac.
# Runs only when you run it. Stops, and changes nothing, if anything is in the way.

set -euo pipefail

LIVE="$HOME/.agents"
PYTHON=/usr/bin/python3

stop() {
  printf '%s\n' "$@" >&2
  exit 2
}

# Everything is in a function because the update can replace this file.
main() {
  if [ -L "$LIVE" ] || [ ! -e "$LIVE/.installed.json" ]; then
    stop "There is no installed harness at $LIVE. Run the install line from the README first."
  fi

  git -C "$LIVE" fetch --quiet origin main
  "$PYTHON" -B "$LIVE/scripts/install.py" verify

  # Skills go live the moment the files change, so check the new version first.
  # It is not local: the cleanup below runs after this function ends.
  staged="$(mktemp -d)"
  trap 'rm -rf "$staged"' EXIT
  git -C "$LIVE" archive origin/main | tar -x -C "$staged"
  "$PYTHON" -B "$staged/scripts/install.py" plan

  git -C "$LIVE" merge --quiet --ff-only origin/main
  "$PYTHON" -B "$LIVE/scripts/install.py" install
  printf '%s\n' "Up to date with $(git -C "$LIVE" log -1 --format='%h %s')"
}

main "$@"
