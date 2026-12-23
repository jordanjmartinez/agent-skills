---
name: security-hardening
description: Assess security risks in proposed designs, code, and configurations for network engineering, Python automation, API integrations, and infrastructure automation. Report evidence and recommended corrections through a read-only assessment.
disable-model-invocation: true
---

# Security Assessment

Assess the agreed target and leave its implementation, configuration, and state
unchanged. Read applicable instructions, coding standards, project terminology,
and relevant architectural decisions. Follow organizational security policy,
least privilege, and data-classification rules.

## 1. Establish scope and authorization

Record the artifacts or target revision, environment or tenant, assets, exclusions,
and permitted checks. Verify target identity and authority before acting. Tool
availability and access do not establish authorization. Production access,
permission expansion, installations, intrusive testing, and external data
transmission require separate explicit authorization. Keep this assessment
read-only and stop affected checks if identity, policy, or authorization is unclear.

Keep the assessment proportional to the target and request. For an individual
skill, script, or API integration, assess its actual security risks and the
boundaries it touches. Enterprise network audits, penetration testing, and
comprehensive compliance assessments are outside a narrow assessment.

Run approved diagnostics only within scope. An approved check that can execute
target-controlled code also requires explicit execution authorization and verified
OS-enforced isolation. This includes tools that load target-controlled configuration,
plugins, or dependency resolvers. Use static inspection when execution controls
cannot be established. See [Execution isolation](references/ASSESSMENT-PROCEDURES.md#execution-isolation).

## 2. Map attack surfaces and trust boundaries

Identify entry points, who controls each input, sensitive operations, identities,
privileges, external services, and data stores. Trace boundaries between network
zones, users, tenants, environments, and tools. Start with the applicable prompts
in [Security References](references/SECURITY-REFERENCES.md). Follow material leads beyond
the listed prompts and tools within the authorized scope. If evidence points
outside that scope, record the limitation and obtain separate authorization
before expanding the assessment. Apply the same workflow to proposed designs and
existing systems. Separate documented design and inferred risk from observed
implementation and runtime behavior.

## 3. Investigate and verify

Trace material concerns from the input or configuration through applicable controls
to the sensitive operation and potential impact. Cite supporting evidence, actively
seek counterevidence, and identify the conditions that make the issue reachable.
An alert alone does not establish the defect or runtime impact. Use
[Evidence and scanner procedures](references/ASSESSMENT-PROCEDURES.md) for investigative detail.

Inspect existing checks and CI. Select a proportionate set of approved, relevant
diagnostics and run them when available, permitted, and safe. Verify coverage,
completion, and actual results. Record why relevant alternatives were omitted and
why anything was unavailable, blocked, or unsuccessful. Preserve confidentiality
in commands, tool output, reports, and retention. Use only approved destinations
and retain only necessary, sanitized artifacts within policy.

### Use the security auditor

Follow any user opt-out. Otherwise, use a fresh `security-auditor` that does not
inherit the main conversation in either of these modes:

- **Independent investigation:** Required when the target is high risk under the
  global instructions. Examples include firewall policy, identity and access,
  credentials, and automation that changes production. Give the auditor the agreed
  scope and evidence, and withhold your findings and suspicions.
- **Finding verification:** Required before you report a Critical or High finding,
  unless the independent investigation already reached it. Give the auditor the
  question and evidence, and withhold your conclusion at first.

Handle other assessments directly. Use the auditor for them only when a distinct
question needs specialist investigation, and tell the user why.

For routine local inspection, allow scoped file reads and search. Supply any needed
Git diff or history because the auditor may be unable to run Git. Scope and
read-only conduct are behavioral boundaries and apply in workspace-write sessions.
Report technical restrictions only when verified in the active runtime.

For sensitive data, policy requirements, or possible side effects that
require containment, follow the reviewer handoff guidance below and verify
the relevant controls. If the user opts out or the required auditor or controls
are unavailable, continue within the authorized scope in the main session.
Report independence or evidence limits that affect the findings.

Supply the relevant skill guidance and a scoped brief using
[Reviewer handoffs](references/ASSESSMENT-PROCEDURES.md#reviewer-handoffs). The main agent
handles separately authorized diagnostics and external or live checks.

Collect final findings from each reviewer and confirm completion before reporting.
Reconcile disagreements against the evidence. If a reviewer fails, follow the
independent review rule in the global instructions. When a check cannot be
completed, disclose the gap and keep the affected conclusions appropriately bounded.

## 4. Classify and report

Separate severity from finding confidence. Apply organizational severity definitions
or use Critical, High, Medium, and Low based on impact and prerequisites.

- **Confirmed:** Evidence establishes the defect and its relevant prerequisites.
  State whether runtime impact was observed.
- **Requires validation:** A plausible concern depends on specific missing evidence
  or assumptions.
- **Rejected:** Counterevidence defeats the claim. Retain material rejection reasons.

Report the assessed target, scope, trust boundaries, and actual coverage. For each
finding, give severity, confidence, location, evidence and counterevidence, impact,
and the recommended correction. Include scanner selection, checks run, outcomes,
verification limits, material exclusions, and unresolved assumptions. Separate
potential design risk from observed behavior and bound conclusions to the
evidence reviewed.

Deliver the report and stop. A later remediation request uses a separately
authorized planning, implementation, and verification workflow.
