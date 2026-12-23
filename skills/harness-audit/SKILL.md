---
name: harness-audit
description: Audit coding agent execution using session logs and observable evidence. Verify skill invocations, instruction loading, companion file retrieval, subagent activity, model selection, and workflow compliance.
disable-model-invocation: true
---

# Harness Check

Audit what a coding agent actually did using session records and observable evidence.
Default to the current session and the user's requested scope.

## Workflow

1. **Find evidence.** Use relevant transcripts, tool records, logs, configuration,
   permission events, and execution metadata. Consult the current harness's available
   documentation for diagnostic capabilities and storage locations; paths and schemas
   may differ across versions. Inspect only the relevant session and time range.
2. **Verify the question.** Compare observed events with the applicable instructions
   and agreed requirements. For specialized questions, read only the matching sections
   of [Diagnostic checks](references/diagnostic-checks.md): instruction loading, skill
   execution and composition, subagents and models, workflow compliance, or context
   management. For sequences, reconstruct event order using recorded timestamps and
   timezone when available, keeping inferred transitions distinct from observed ones.
3. **Report.** Lead with the finding, give the supporting evidence and available event
   references, state material limitations once, and recommend the smallest useful next
   step. Use a timeline or verification table only when it clarifies the question;
   avoid repeating the same finding in multiple report sections or reproducing whole logs.

The audit is complete when the user can distinguish what happened, what supports that
conclusion, what remains unknown, and what to investigate next.

## Evidence rules

- Separate observed events from hypotheses. Configuration, file presence, intended
  behavior, and response quality do not establish runtime execution or compliance.
- Report missing evidence as uncertainty rather than failure. A successful outcome
  alone does not verify every expected procedure; assign a cause only when supported.
- Use these assessments where useful: **Verified** (direct evidence), **Partially
  verified** (important details missing), **Failed** (confirmed error or unmet
  requirement), **Unverified** (insufficient evidence), **Not applicable** (outside scope).
- Report unavailable evidence explicitly. Invent neither tool calls, timestamps,
  results, transitions, token counts, nor access to private reasoning or complete
  model context.

## Safety and approval

- Audit read-only by default. Do not change application code, skills, global
  instructions, subagent/model configuration, or logs. Corrective actions require
  separate approval; keep auditing distinct from remediation.
- Launch no unrelated subagents merely to audit the harness.
- Respect access controls and organizational data-handling policies. Inspect unrelated
  sessions only with authorization; never bypass controls to obtain evidence.
- Redact secrets and confidential data, minimize reproduction of private conversations,
  and do not transfer session logs to external services.
