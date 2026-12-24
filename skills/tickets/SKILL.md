---
name: tickets
description: Turn agreed work into tickets, and create them as GitHub issues after approval.
disable-model-invocation: true
---

# Tickets

Write tickets from the approved plan, the conversation, or the work the user
names. Read enough of the repository to get the facts right, and leave its
files unchanged. Ask only when an open decision would change what a ticket
asks for.

## Draft

Make each ticket one coherent piece of work that can be verified on its own,
preferably suitable for one branch and one pull request. Start the title with
a verb. Use the repository's issue template if it has one. Otherwise use this
layout.

```markdown
## Problem

What is wrong or missing, with the evidence.

## Do

- [ ] One concrete step.

## Done when

- A result that someone can check.

Risk: low, moderate, or high, because of a stated reason.
```

Use "high" as the global instructions define high risk. If a ticket must wait
for another, put the other one first and add a plain line, such as "Do this
after #3" or "Do this after draft 1". Do not set blocking links or sub-issues.

Check the repository's guidance for where work is tracked. If it is somewhere
else, or `gh` cannot be used, give the drafts as text to paste instead of
creating issues.

For GitHub, get the target with `gh repo view --json nameWithOwner,visibility`.
Look for open duplicates of each draft with
`gh issue list --repo <owner>/<name> --search '<words>'`, and report any likely
match. Leave quotes and backticks out of the words, because the shell could run
them.

Leave credentials out of every ticket. For a public repository, also leave out
customer names, internal addresses, and other private details.

## Get approval

Show every draft in one message, numbered, with the target repository and
whether it is public. Tell the user what you left out.

Then wait. One yes covers every draft shown. The user can also choose some,
such as "create 1 and 3". After changing a draft, show it again and wait again.

## Create

Create only the approved drafts, in order, in the repository shown.

```bash
gh issue create --repo <owner>/<name> --title '<title>' --body-file - <<'TICKET'
<body>
TICKET
```

Keep the quotes around the title and around the first `TICKET`. They stop the
shell from running anything in the text, such as a command in backticks. Write
an apostrophe in the title as `'\''`. If a line of the body is exactly `TICKET`,
use a different marker word in both places. Otherwise the text ends at that
line and the rest runs as commands.

Replace a reference to another draft with its new issue number, and change
nothing else. If the user did not approve the draft it refers to, ask what the
line should say before creating anything.

If a command fails, do not run the next one. The issue may exist anyway, and
GitHub's search can miss a new one. List the newest issues with
`gh issue list --repo <owner>/<name> --state all --limit 20`, without
`--search`. Retry once, and only if the issue is missing. If that fails too,
list the newest issues again and stop. Report which tickets exist and which do
not.

Only create issues. Leave editing, closing, labels, and assignees to the user.

## Finish

Link each new issue. Then name the next step for the user to start:
[git-ops](../git-ops/SKILL.md) for a branch or worktree, followed by
[implement](../implement/SKILL.md) if the approach is approved, or
[agentic-planning](../agentic-planning/SKILL.md) if it is not.
