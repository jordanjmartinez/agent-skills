---
name: harness-architecture
description: Assess whole agent harness architectures and improve agent reliability. Use for instruction hierarchy, skill interactions, runtime consistency, tool and observation design, and failure recovery.
metadata:
  origin: ECC
---

# Agent Harness Construction

Use this skill when you are improving how an agent plans, calls tools, recovers from errors, and converges on completion.

## Architecture Assessment

Identify the authoritative instruction sources and their precedence. Trace how
skills interact and document where runtimes are expected to differ. Distinguish
configured behavior from observed behavior. Tie each recommendation to a
concrete reliability problem or tradeoff.

## Core Model

Agent output quality is constrained by:
1. Action space quality
2. Observation quality
3. Recovery quality
4. Context budget quality

## Action Space Design

1. Use stable, explicit tool names.
2. Keep inputs schema-first and narrow.
3. Return deterministic output shapes.
4. Avoid catch-all tools unless isolation is impossible.

## Granularity Rules

- Use micro-tools for high-risk operations (deploy, migration, permissions).
- Use medium tools for common edit/read/search loops.
- Use macro-tools only when round-trip overhead is the dominant cost.

## Observation Design

Every tool response should include:
- `status`: success|warning|error
- `summary`: one-line result
- `next_actions`: actionable follow-ups
- `artifacts`: file paths / IDs

## Error Recovery Contract

For every error path, include:
- root cause hint
- safe retry instruction
- explicit stop condition

## Context Budgeting

1. Keep system prompt minimal and invariant.
2. Move large guidance into skills loaded on demand.
3. Prefer references to files over inlining long documents.
4. At phase boundaries, preserve decisions and open work. Leave manual compaction or a fresh session to the user under the standing continuity policy.

## Architecture Pattern Guidance

- ReAct: best for exploratory tasks with uncertain path.
- Function-calling: best for structured deterministic flows.
- Hybrid (recommended): ReAct planning + typed tool execution.

## Benchmarking

Track:
- completion rate
- retries per task
- pass@1 and pass@3
- cost per successful task

## Verify The Work Product

Define observable completion criteria before work starts. Keep queue selection,
session hosting, action selection, and result validation separate. Use existing
project or harness checks for artifacts and [`skill-evals`](../skill-evals/SKILL.md)
for changes to skill behavior. Report what passed, failed, or could not be
verified. Refer specific execution audits to [`harness-audit`](../harness-audit/SKILL.md)
and session retrospectives to [`review-for-agents`](../review-for-agents/SKILL.md),
respecting their invocation policies.

## Anti-Patterns

- Too many tools with overlapping semantics.
- Opaque tool output with no recovery hints.
- Error-only output without next steps.
- Context overloading with irrelevant references.
