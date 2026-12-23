# Conflict Resolution

Identify the intended behavior of the combined changes.

## Identify the operation and versions

Keep investigation read-only. Start with `git --no-optional-locks status`
and `git ls-files -u -z`. Record the operation, unmerged paths, and relevant
existing worktree and index changes, including any resolution already in
progress. Check operation state using Git-resolved paths (`git rev-parse
--git-path`) and refs when status is ambiguous. Use `MERGE_HEAD` for a merge,
`git rebase --show-current-patch` for a rebase, and `CHERRY_PICK_HEAD` when
available for a cherry-pick. Stash application can leave unmerged entries
without an operation to continue. Use a verified stash reference or report
the uncertainty.

Read the recorded base (stage 1) and sides (stages 2 and 3) where available,
using `git show :<stage>:<path>` or the recorded object IDs. Name each version
by its role in this operation. During rebase, stage 2 is the history rebuilt
so far and stage 3 is the side being replayed. Account for absent stages,
renamed or deleted paths, and mode changes. Read the current working copy
to account for existing edits. If Git recorded no usable base, use verified
operation-specific evidence and state the limitation.

## Reconstruct intent and propose a resolution

Compare each side with its base. Read the relevant commits, requirements,
tests, and surrounding code. Explain what behavior each change protects
and distinguish evidence from inference. Trace interactions through nearby
files Git merged cleanly, especially callers, schemas, defaults, and
dependencies. A marker-free file can still break the combined behavior.

Propose the smallest result that preserves compatible behavior. Where
requirements clash, describe the alternatives and consequences and ask the
user to choose. Include the paths to change, behavior each edit preserves,
and checks that will verify it. If several conflict groups are independent
or a consequential decision benefits from a second reading, use authorized
read-only subagents when available. Give each a bounded question and
reconcile their evidence before presenting a recommendation.

## Apply authorized edits

Get approval for the proposed working-tree edits. Before editing, recheck
the operation, affected index entries, and working copies against what was
reviewed. Preserve unrelated work, including edits in the same file. If
the state changed materially, investigate the new scope and renew approval
as needed. Apply only the approved paths and changes.

Working-tree approval covers editing and local verification. Require
explicit authorization for each additional Git action, including staging,
continuing, skipping, aborting, dropping a stash, rewriting history,
committing, or pushing. Stage only approved paths when authorized. If
staging an entire conflict path would include unrelated edits, surface
that before staging. A later conflict with a different scope needs a fresh
proposal.

## Verify and report

Review the resulting diff for intent, scope, and leftover markers. Run
`git diff --check` and inspect status and unmerged entries. If staging was
authorized, also check the staged diff and confirm the approved paths have
the expected index state. An edited path can remain unmerged in the index
until staged.

Choose checks that exercise the combined behavior:

- **Python** Run focused tests for the affected behavior and callers.
- **JSON, YAML, and configuration** Use the project's parser or schema
  checks. Check duplicate keys, types, order where meaningful, and values
  or defaults as read by the consumer.
- **Terraform** Check formatting and validate locally when the project is
  ready for validation. Review affected addresses, references, and inputs.
- **Dependencies** Reconcile manifest requirements first. Verify the
  lockfile with the project's package manager or regenerate it within the
  approved scope. Review the resulting version changes.

Report what was preserved, the checks and their results, unresolved
decisions, and remaining Git actions. Read [Guided Commands](GUIDED-COMMANDS.md)
if the user is running commands and [Hygiene and Delivery](HYGIENE-AND-DELIVERY.md)
for commit or push readiness. Changes beyond reconciliation need their own
authorization.

[Git merge](https://git-scm.com/docs/git-merge) ·
[Unmerged index entries](https://git-scm.com/docs/git-ls-files) ·
[Git rebase](https://git-scm.com/docs/git-rebase) ·
[Git cherry-pick](https://git-scm.com/docs/git-cherry-pick) ·
[Git stash](https://git-scm.com/docs/git-stash)
