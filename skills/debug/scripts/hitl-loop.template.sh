#!/usr/bin/env bash
# Guided reproduction template. Edit the marked block, then have the user run
# the adapted script in their terminal. Use step for actions and
# capture_yes_no for observations with a yes/no answer.
#
# The script reports observation names and normalized answers only. Handle
# sign-in outside the prompts and share any needed logs separately, sanitized.
# Exit status reports whether the prompts completed. Read the observations to
# determine whether the symptom occurred.

set -euo pipefail

observations=()

step() {
  printf '\n>>> %s\n    [Enter when done] ' "$1"
  if ! read -r _; then
    printf '\nSession ended before all prompts were answered.\n' >&2
    return 1
  fi
}

capture_yes_no() {
  local key="$1" question="$2" answer
  if [[ ! "$key" =~ ^[A-Z][A-Z0-9_]*$ ]]; then
    printf 'Observation names must use uppercase letters, digits, or underscores, starting with a letter.\n' >&2
    return 1
  fi

  printf '\n>>> %s\n' "$question"
  while true; do
    printf '    [y/n] '
    if ! read -r answer; then
      printf '\nSession ended before all prompts were answered.\n' >&2
      return 1
    fi
    case "$answer" in
      [Yy]|[Yy][Ee][Ss]) observations+=("$key=yes"); return 0 ;;
      [Nn]|[Nn][Oo]) observations+=("$key=no"); return 0 ;;
      *) printf '    Enter yes or no.\n' ;;
    esac
  done
}

# --- edit below ---------------------------------------------------------

step "Open the test app, then open the report you want to export."
capture_yes_no EXPORT_FAILED "Click Export. Did the reported error occur?"

# --- edit above ---------------------------------------------------------

printf '\n--- Observations ---\n'
if (( ${#observations[@]} )); then
  printf '%s\n' "${observations[@]}"
fi
