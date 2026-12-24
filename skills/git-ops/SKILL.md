---
name: git-ops
description: Guide Git commands, review repository hygiene, prepare branches, worktrees, and commits, verify delivery, and reconcile conflicts.
disable-model-invocation: true
---

# Git

Start this workflow on explicit invocation. Establish the repository, the
requested result, and who will run the commands. Inspect the branch, working
tree, and index locally before recommending or taking action. Keep command
output and evidence sanitized, and preserve pre-existing and unrelated work,
including partially staged files and unrelated edits within the same file.

Start with read-only inspection. A request to review, plan, or prepare changes
authorizes analysis and recommendations. A direct request to perform a specific
action can authorize that action within the agreed scope. Require explicit
authorization for each action that changes repository state or contacts a
remote. If the requested action is already authorized, proceed within its
scope once its checks pass. Worktrees are the exception. Creating one,
removing one, or deleting its branch waits for a yes after you show the
details, even when the user asked for it directly. Implementation and
verification results do not trigger Git operations.

Use the references that match the request:

- [Guided commands](references/GUIDED-COMMANDS.md) for user-run commands with one
  verified checkpoint at a time.
- [Hygiene and delivery](references/HYGIENE-AND-DELIVERY.md) for ignore rules,
  tracked content, staging plans, commit messages, and commit or push
  readiness. Apply its checks before recommending or running a commit or push.
- [Worktrees](references/WORKTREES.md) for working on separate tickets at the
  same time, and before creating or removing a worktree.
- [Conflict resolution](references/CONFLICT-RESOLUTION.md) for conflicts during
  a merge, rebase, cherry-pick, or stash application.

For a requested branch action, check the repository's contribution guidance,
current branch, intended base, and local work before choosing a branch or
switching. Follow repository naming and branching conventions. Where the
repository leaves the choice open, prefer a short-lived branch for one purpose
from the appropriate base. Name it `issue/<id>-<slug>` for a tracked issue. For
other work, use the closest of `feature/<slug>`, `fix/<slug>`, or
`refactor/<slug>`. Confirm the base from repository evidence. If
current remote state is needed, obtain authorized access or ask for sanitized
evidence from the user.

Never edit files, stash changes, or switch branches in a folder that another
agent is using. Git does not record who is working where. Treat every worktree
as in use unless this session started in it or the user assigned it to you.
