---
name: implement
description: Have the agent implement an approved approach with explicit authorization.
disable-model-invocation: true
---

# Implement

The agent writes the code. Before editing or delegating implementation,
confirm both the user's approval of the implementation approach and their
explicit authorization to execute it. The user can give both together.
Honor authorization already given for the agreed scope. If the approach
is missing or unapproved, stop and ask the user to run [`agentic-planning`](../agentic-planning/SKILL.md),
which only they can start. If execution authorization is missing, ask for it
before starting implementation.

Build to the approved approach and any other requirements the user supplied.
If the user points to a written source, such as an assigned issue, read it
where you have authorized access and name what you read before starting. If
you cannot read it, ask the user for the relevant part. Clarify ambiguous
references and consequential conflicts before working on the affected scope.

Read and apply [tdd](../tdd/SKILL.md) where possible at the agreed test boundary. Run configured type
checks, linting, and targeted tests during implementation, then run the
full project verification.

For each test written after the code it checks, including one that fills a gap
found later, prove that it can fail. In a temporary copy outside the project,
confirm that the test passes and runs the copy's code. Then break the behavior
there and confirm that the test fails for that reason, not from a setup error.
If it still passes, fix the test and repeat. If this cannot be done safely,
report the test as unproven.

Before the code review, read [Calling test-engineer](../../agents/test-engineer/CALLING-RULES.md)
at `~/.agents/agents/test-engineer/CALLING-RULES.md` when the change is high
risk under the global instructions, touches shared code, or has tests that
might not catch a failure. It covers when to get an independent check of the
tests and how to use the result. After filling any gaps, rerun the full
project verification.

Apply [code-review](../code-review/SKILL.md) when implementation is complete. Present the findings
and a concise walkthrough with actual verification results and any
limitations. For each test written first, include the failing result from
before the change and the passing result after it, so the PR can show both.
For each test written after the code, include the passing and failing results
from the temporary copy.

Obtain approval before applying review fixes. After applying them, rerun the
affected checks, review only the fixes, and present the results. When no
approved fixes remain, name the next step, which is [git-ops](../git-ops/SKILL.md) for commits
and pushes, then [prepare-pr](../prepare-pr/SKILL.md) for the PR body. Obtain separate authorization
for commits, pushes, PR publication, tracker changes, or merges.
