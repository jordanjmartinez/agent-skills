#!/bin/bash
# Install the agent harness into ~/.agents and set up the hosts you name.
#
#   curl -fsSL https://raw.githubusercontent.com/jordanjmartinez/agent-skills/main/install.sh | bash -s -- claude
#
# Hosts: claude, codex, copilot, or all. Name one or more.
# Using a fork? Change this address to yours.
REPO="${AGENT_SKILLS_REPO:-https://github.com/jordanjmartinez/agent-skills}"

set -euo pipefail

LIVE="$HOME/.agents"
# Apple's own copy, so the result does not depend on what else is installed.
PYTHON=/usr/bin/python3

stop() {
  printf '%s\n' "$@" >&2
  exit 2
}

# Reduce the common ways to write one GitHub address to a single form.
plain_address() {
  local address="${1%/}"
  address="${address%.git}"
  address="${address/#git@github.com:/https://github.com/}"
  printf '%s' "${address/#ssh:\/\/git@github.com\//https://github.com/}"
}

# Everything is in a function so that a partly downloaded script does nothing.
main() {
  [ "$(uname)" = Darwin ] || stop "This installer supports only macOS for now."
  xcode-select -p >/dev/null 2>&1 ||
    stop "Apple's Command Line Tools are missing. Run this, then try again:" "  xcode-select --install"

  if [ $# -eq 0 ] && [ ! -e "$LIVE/.installed.json" ]; then
    stop "Name at least one host: claude, codex, copilot, or all."
  fi
  local host
  for host in "$@"; do
    case "$host" in
      claude | codex | copilot | all) ;;
      *) stop "Unknown host: $host. Use claude, codex, copilot, or all." ;;
    esac
  done

  if [ -L "$LIVE" ]; then
    stop "$LIVE is a link. Move it, then run the same command again."
  elif [ -e "$LIVE" ]; then
    local origin
    origin="$(git -C "$LIVE" config --get remote.origin.url 2>/dev/null || true)"
    if [ ! -d "$LIVE/.git" ] || [ "$(plain_address "$origin")" != "$(plain_address "$REPO")" ]; then
      stop "$LIVE already exists and did not come from $REPO." \
        "Move it, then run the same command again."
    fi
  else
    # Check a temporary copy first, so a refused install leaves nothing behind.
    # It is not local: the cleanup below runs after this function ends.
    staged="$(mktemp -d "$HOME/.agents-new.XXXXXX")"
    trap 'rm -rf "$staged"' EXIT
    git clone --quiet "$REPO" "$staged/agents"
    # Without a chosen email, Git would put this Mac's network name in commits.
    git -C "$staged/agents" config user.useConfigOnly true
    "$PYTHON" -B "$staged/agents/scripts/install.py" plan "$@"
    mv "$staged/agents" "$LIVE"
  fi

  "$PYTHON" -B "$LIVE/scripts/install.py" install "$@"
  printf '%s\n' "Done. Restart any open sessions. To update later, run ~/.agents/update.sh"
}

main "$@"
