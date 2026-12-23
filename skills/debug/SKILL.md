---
name: debug
description: Diagnosis loop for hard bugs and performance regressions. Use when the user says "diagnose", "debug this", or reports something broken, throwing, failing, or slow.
---

# Debug

## Reproduce the symptom

Establish expected and observed behavior, the relevant environment, and the
conditions that trigger the symptom. Run the smallest practical check that
detects that symptom, such as a test, CLI invocation, or benchmark. Preserve
the original scenario and rerun after reducing the inputs or steps.

For intermittent bugs, record the conditions, number of runs, and failure
rate. For performance regressions, capture a baseline under a representative
workload and compare repeated measurements under equivalent conditions.

Prefer a local or isolated environment. Obtain explicit authorization before
production access or disruptive probes. Capture only necessary evidence and
sanitize commands, logs, and artifacts before sharing them.

When a person must perform a step, adapt the
[guided script](scripts/hitl-loop.template.sh) for them to run in their own
terminal, or ask them to follow the steps and report sanitized observations.
If a safe reproduction is unavailable, inspect available artifacts and code,
state what remains unverified, and request the smallest missing evidence.

## Isolate the cause

Use evidence to choose plausible causes and state what would distinguish
them. Use the smallest useful probe and vary one factor at a time where
practical. Distinguish the supported cause from remaining uncertainty.

## Verify the result

For diagnosis alone, report the cause and supporting evidence, or the best
supported explanation and its limits.

When a fix is authorized for a bug that is high risk under the global
instructions or in shared code, first read
[Calling test-engineer](../../agents/test-engineer/CALLING-RULES.md) at
`~/.agents/agents/test-engineer/CALLING-RULES.md`. It covers when
test-engineer writes the regression test instead of you.

When a fix is authorized, use [`tdd`](../tdd/SKILL.md) to
write a regression test at an appropriate agreed boundary where feasible,
unless test-engineer is writing it.
Check that it detects the actual unfixed symptom. If that evidence is
unavailable, report the gap.

After the fix, rerun the original scenario or performance comparison and
report the result. Remove temporary instrumentation created for the investigation.
Suggest [code-review](../code-review/SKILL.md) when the fix is high risk under the global instructions
or changes shared code.
