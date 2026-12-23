---
name: sharpen-prompt
description: Transform rough ideas, requests, and engineering assignments into clear, scoped, actionable prompts for coding agents without executing the resulting prompt.
disable-model-invocation: true
---

# Sharpen Prompt

Turn the user's request into a ready-to-copy prompt that preserves their intent and scope. Use the shortest prompt that reliably communicates the assignment.

**Prepare the prompt; do not execute it.** Context discovery is read-only: do not implement, modify files, commit, push, or publish. Recommend relevant skills without invoking them.

Follow applicable global and project instructions, including security, privacy, and approval boundaries. Preserve those boundaries in the prompt; exclude secrets and unnecessary confidential material, and never prepare instructions that bypass controls.

## Understand and clarify

Establish the objective, expected deliverable, constraints, and decisions that belong to the user. Distinguish the desired outcome from a proposed solution; explain concerns before proposing a change of direction.

Use existing conversation context. For repository-specific requests, inspect only the relevant instructions, documentation, source, tests, or Git changes needed to resolve technical facts. Follow global context-discovery guidance rather than exploring broadly or accessing unrelated information.

Ask focused questions about consequential ambiguities that investigation cannot resolve, offering a recommendation when useful. Leave routine implementation choices flexible. If unresolved details can remain open without undermining the prompt, label them as assumptions or open questions. Do not invent requirements, technical facts, root causes, or verification evidence.

When substantial engineering decisions remain, recommend [`interview-me`](../interview-me/SKILL.md) for the requirements discussion. Include [`project-memory`](../project-memory/SKILL.md) when the user wants to record decisions.

## Construct and check

Write direct instructions for the intended work, emphasizing desired outcomes over unnecessary implementation prescriptions. Preserve the distinction between implementation, investigation, review, and learning, including any read-only or incremental-teaching boundaries.

A paragraph may suffice. For larger assignments, include only useful sections: objective, context, requirements, constraints, acceptance criteria, out of scope, expected deliverable, and open questions.

- Distinguish requirements from preferences and verified facts from assumptions.
- Make completion criteria concrete and verifiable without adding requirements.
- Reference instructions and project documents available to the receiving agent instead of repeating them. Consult [`writing-for-agents`](../writing-for-agents/SKILL.md) when detailed writing guidance is needed.
- Recommend an installed skill when it provides a useful entry point; verify availability and supported invocation syntax. If the workflow is unclear, recommend [`ask-agent`](../ask-agent/SKILL.md) if available. An ordinary prompt needs no skill invocation.

Before presenting, check that the prompt preserves the original objective, scope, and important constraints; addresses or identifies consequential ambiguities; and makes completion recognizable. Remove repetition and irrelevant context.

## Present the result

### Sharpened prompt

Put the complete, ready-to-copy prompt in a single code block, including a recommended skill invocation when appropriate.

### What changed

Briefly explain significant improvements when useful; omit commentary on minor wording changes.

### Open questions

List unresolved decisions that materially affect the assignment. Omit this section when none remain.
