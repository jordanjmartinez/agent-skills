# Guided Commands

The user runs each guided command. The agent explains the command and
verifies the result through local, read-only inspection. Leave commands that change repository state or contact
a remote to the user.

## Establish the goal

Agree on the repository and the result the user wants. Check the current
branch, working tree, and staging area before suggesting a command. For
practice without a delivery goal, guide the user in a scratch repository.

Cover ordinary Git work such as inspecting changes, staging or unstaging
selected files or hunks, creating or switching branches, committing, and a
requested normal push. Walk through recovery, destructive operations, or history
rewrites only when specifically requested. Before proposing a commit or
push, use the applicable checks in [Hygiene and Delivery](HYGIENE-AND-DELIVERY.md)
for the exact content and, for a push, the destination and outgoing commits.
For a push, have the user obtain current, sanitized evidence of the actual
destination and remote refs. Then verify the exact outgoing range and required
checks locally. If evidence is missing, stale, or mismatched, keep push
readiness pending and request only the missing or corrected evidence. Once
verified, give the push command for the user to run.

## Guide and verify one command

1. Give one command and where to run it. Explain why it is next, what it
   touches, and what output or state the user should expect. Wait for the user
   to run it.
2. Inspect the resulting state locally and read-only. For example, use
   `git --no-optional-locks status --short --branch` for the branch and
   working tree, or inspect the staged changes when verifying what was
   staged. If the result cannot be checked locally, ask for the smallest
   useful sanitized evidence and wait.
3. State what was verified. If the outcome differs from what was expected,
   explain the discrepancy and pause before suggesting recovery. Once the
   checkpoint is verified, give the next command or summarize the final
   repository state if the goal is complete.
