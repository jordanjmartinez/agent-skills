# Diagnostic checks

Consult only the sections relevant to the requested audit. Shared evidence and safety
rules are in the skill entrypoint.

## Instruction loading

Identify relevant global, project, and modular instructions, user profiles, source
paths, and discovery/loading events. Distinguish:

- **Present:** the file exists.
- **Discovered:** the harness recognized it.
- **Loaded:** its contents entered the agent's context.
- **Applied:** observable behavior followed it.
- **Unverified:** evidence cannot establish the state.

Report supported conflicts, duplicated instructions, and precedence issues. Presence
does not prove loading, and loading does not prove compliance.

## Skill execution and composition

For each relevant skill, record its name and source path, user- or model-initiated
invocation, invocation event and timestamp when available, file reads, companion
retrieval, dependent skills, and observed workflow behavior.

Distinguish harness discovery, explicit invocation, an ordinary SKILL.md read,
apparent behavioral compliance, and execution established by logs. When behavior
matches a skill without an invocation event, report behavioral evidence rather than
confirmed invocation.

For dependencies, establish whether the parent was invoked, each dependency was
available and invoked or read, required companions were consulted, and expected
behavior followed. A skill reference does not establish automatic loading. Report
missing, skipped, or unverified dependencies; show only evidenced relationships.

## Subagents and models

For each relevant agent, establish identity/type, objective, launch and completion or
failure times when available, status, returned findings, and whether the parent
received and handled them. Use observed states: requested, running, completed, failed,
cancelled, or unverified.

Verify status through task metadata or session records. A parent's claim to be waiting
does not establish active execution. Distinguish active execution time from elapsed
time since creation.

Distinguish configured model preference, requested/dispatched model, automatic routing,
and actual executing model. Report the executing model as unknown when unverified.

For failures, capture the exact error with sensitive data redacted, known cause,
whether the parent received notification, retry or fallback, and effect on the parent
workflow.

## Workflow compliance

Compare the relevant workflow against applicable skills, global and project
instructions, approvals, and agreed requirements. Check only the branches at issue:

- **Implementation:** required approach discussion, preserved requirements, relevant
  skills, focused changes, executed checks, and engineering walkthrough.
- **Test-driven development:** test written before behavior, expected failure observed,
  implementation added, then a passing test; verify repetition where claimed. Passing
  tests alone do not establish a red-green sequence.
- **Code review:** diff inspection, separate Standards and Requirements evaluation, independent
  agents when required, and findings presented before unauthorized corrections.
- **Learning:** requested teaching mode, explanations grounded in source, comprehension
  checkpoints, and preservation of files where required.
- **Security and approval:** authorization for destructive operations, production
  access/changes, commits, pushes, and PR operations; sensitive-data protection.

## Context management

When context handling is at issue, inspect recorded compaction, clearing, resumption,
handoffs, agent isolation, and project-memory retrieval. Determine whether important
requirements and decisions were preserved, summarized, or potentially lost. Claim
complete context contents or remaining capacity only if the harness exposes them.
