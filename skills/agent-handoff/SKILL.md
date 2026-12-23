---
name: agent-handoff
description: Compact the current conversation into a handoff document for another agent to pick up.
argument-hint: "What will the next session be used for?"
disable-model-invocation: true
---

Write a handoff document summarising the current conversation
so a fresh agent can continue the work.

Save to the temporary directory of the user's OS
($TMPDIR, else /tmp; %TEMP% on Windows) - not the current
workspace.

Use a unique filename and provide its absolute path.

Include:

- Current objective.
- Current repository and branch, if applicable.
- Relevant requirements and decisions.
- Completed work.
- Uncommitted and in-progress changes.
- Verification results.
- Unresolved questions and blockers.
- Recommended next steps.
- Applicable constraints and approval boundaries.

Verify the current repository state using read-only
Git commands when applicable.

Distinguish completed, proposed, and unverified work.

Include a "Suggested Skills" section in the document,
naming which skills the next agent should invoke.

Recommend only skills known to be available in the
receiving harness. If availability is unknown, instruct
the receiving agent to check before invocation.

Do not duplicate content already captured in other
artifacts (specs, plans, ADRs, issues, commits, diffs,
glossaries, or reports).

Reference them by path or URL instead.

Redact any sensitive information, such as API keys,
passwords, credentials, confidential data, or personally
identifiable information.

If the user passed arguments, treat them as a description
of what the next session will focus on and tailor the
document accordingly.

Include a short continuation prompt that the user can
paste into the receiving agent.

Do not modify application code, commit changes, clear
the current session, or start another session.

Leave those decisions to the user.

