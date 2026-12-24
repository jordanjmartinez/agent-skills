---
name: agentic-planning
description: Agree on an actionable approach to an engineering task before implementation.
disable-model-invocation: true
---

# Plan

Help the user reach an approach they can explain, implement, and review.

Use the user's request, the conversation, any assigned issue, and proportionate read-only investigation to establish the desired outcome and relevant facts. Follow applicable instructions, coding standards, and project conventions. When evidence is insufficient to choose a fix, make investigation the next step in the plan.

Delegate distinct planning assignments when complexity, risk, or the value of independent investigation justifies the coordination. Handle straightforward tasks directly. Give each subagent a defined scope and share relevant repository findings with source references. Run independent assignments concurrently where practical. Require findings backed by evidence, with assumptions and gaps identified. Synthesize the findings into one plan and resolve disagreements against the requirements and evidence.

Ask only about unresolved decisions that could materially change behavior, scope, risk, or rework. Resolve discoverable facts through investigation and use project conventions for routine choices. Ask the user about decisions they own. For requirements that need the assigning engineer’s input, give the user a focused clarification to take back and mark the affected steps as conditional.

Ask independent questions in the same round. Wait for the answers before asking questions that depend on them. Word each question so “yes” accepts your recommendation, and briefly explain the tradeoff.

```text
❓ **Q1** - **<decision>**
<yes-or-no question>

➡️ <recommendation and why>
```

For complex or high-risk plans, give a separate subagent the synthesized draft. Ask it to check for missing requirements, unsupported assumptions, unnecessary complexity, and verification gaps. Collect each reviewer’s final findings, confirm completion, and evaluate all relevant feedback before presenting the plan. If the reviewer fails, follow the independent review rule in the global instructions and say in the plan when the check was not independent.

When no consequential decisions within the user’s authority remain, present the plan inline in plain English. Cover the intended outcome, the steps, why the approach fits, and how to verify the result. For work that needs tests, name the test boundary, meaning the interface the tests will exercise, so approving the plan settles it. Scale detail to the task and identify any steps that still depend on clarification. Go straight to the plan when no questions are needed.

Ask the user to approve or revise the approach. If the plan holds several pieces that would each suit their own pull request, suggest [`tickets`](../tickets/SKILL.md), which only the user can start, to record them. Keep project files and state unchanged during planning. Use isolated temporary artifacts when needed for verification and clean them up afterward. Save a plan only if the user explicitly requests it. Begin implementation only with explicit authorization, and leave steps that depend on unresolved requirements pending clarification.
