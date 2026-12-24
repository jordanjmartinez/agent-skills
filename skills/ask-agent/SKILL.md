---
name: ask-agent
description: Ask which installed skill or workflow fits the current situation.
disable-model-invocation: true
---

# Ask Agent

Recommend the smallest useful next step, including ordinary work without a
skill. Use the current harness inventory to verify availability and read the
matching skill before recommending it. These routes cover the local engineering
skills. Check the live catalog for built-in and plugin skills when relevant.

Give one next step and a short reason in plain English, then stop. For a
manual-only skill, show the supported invocation for the user to run. Ask only
if a consequential decision prevents routing. The selected workflow owns its
procedure and approval requirements.

## Planning and implementation

Use the user's stated intent or explicit invocation to determine who writes
code. Resolve a missing approved approach through [$agentic-planning](../agentic-planning/SKILL.md).

| Need | Recommend |
| --- | --- |
| Learn how an unfamiliar repository works before the first task | [agent-onboarding](../agent-onboarding/SKILL.md) |
| Explore unresolved requirements or design decisions through questioning | [interview-me](../interview-me/SKILL.md) |
| Explore decisions and record terminology or architecture as it settles | [interview-me](../interview-me/SKILL.md) with [project-memory](../project-memory/SKILL.md) |
| Explore decisions with plain-English guidance throughout and record project knowledge | [interview-me-slowly](../interview-me-slowly/SKILL.md) |
| Establish or approve the implementation approach before coding | [`$agentic-planning`](../agentic-planning/SKILL.md) |
| Turn agreed work into tickets and create them as GitHub issues | [tickets](../tickets/SKILL.md) |
| Write the code yourself with guided exercises and verification checkpoints | [incremental](../incremental/SKILL.md) |
| Have the agent write the code for an approved approach | [implement](../implement/SKILL.md), with explicit implementation authorization |
| Investigate missing facts and save cited findings from primary sources | [`$deep-research`](../deep-research/SKILL.md) |
| Develop a feature or fix test-first | [tdd](../tdd/SKILL.md) |

## Investigation, review, and design

| Need | Recommend |
| --- | --- |
| Diagnose broken behavior or a performance regression | [debug](../debug/SKILL.md) |
| Assess engineering feedback and recommend whether to address, clarify, or challenge it | [`$evaluate-feedback`](../evaluate-feedback/SKILL.md) |
| Review code changes against coding standards and agreed requirements | [code-review](../code-review/SKILL.md) |
| Assess security risks in designs, code, or configurations | [`$security-hardening`](../security-hardening/SKILL.md) |
| Simplify working code while preserving behavior | [code-simplification](../code-simplification/SKILL.md) |
| Define project terminology or record an architectural decision | [project-memory](../project-memory/SKILL.md) |
| Verify what the coding agent did using session evidence | [harness-audit](../harness-audit/SKILL.md) |
| Improve the harness based on lessons from a session | [review-for-agents](../review-for-agents/SKILL.md) |
| Assess the harness architecture, tool design, and completion controls | [harness-architecture](../harness-architecture/SKILL.md) |
| Test skill behavior, activation, or regressions | [skill-evals](../skill-evals/SKILL.md) |
| Write or improve agent-facing instructions or skills | [writing-for-agents](../writing-for-agents/SKILL.md) |

## Delivery and continuity

| Need | Recommend |
| --- | --- |
| Guide Git commands, set up worktrees for separate tickets, check repository hygiene, organize commits, verify delivery, or reconcile conflicts | [git-ops](../git-ops/SKILL.md) |
| Draft a PR body or replacement body text | [`$prepare-pr`](../prepare-pr/SKILL.md) |
| Preserve unfinished work or reasoning for another session or agent | [agent-handoff](../agent-handoff/SKILL.md) |
| Decide how to carry context into the next phase | [Phase boundaries](references/PHASE-BOUNDARIES.md) |

## Requests, learning, and writing

| Need | Recommend |
| --- | --- |
| Prepare a clearer prompt for an agent to use later | [sharpen-prompt](../sharpen-prompt/SKILL.md) |
| Explain what selected or referenced code does | [explain](../explain/SKILL.md) |
| Trace a code path with concrete values | [code-tracing](../code-tracing/SKILL.md), inline by default or guided in chat on request |
| Learn an unfamiliar concept from first principles | [caveman](../caveman/SKILL.md) |
| Rewrite the last reply in everyday words | [plain-english](../plain-english/SKILL.md) |
| Re-explain the last message with the missing context | [wait-what](../wait-what/SKILL.md) |
| Draft a copy-ready email or chat message, or save an email-writing preference | [`$draft-comms`](../draft-comms/SKILL.md) |
