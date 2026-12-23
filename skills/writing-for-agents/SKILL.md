---
name: writing-for-agents
description: Use when writing or editing skills, AGENTS.md, CLAUDE.md, or companion documents they direct agents to consult.
---

# Writing for Agents

When changing the shared harness (its skills, agents, or global instructions), work in the development repository, `~/Developer/agent-skills`. Leave the live copy in `~/.agents` alone. Read [Skill mechanics](references/SKILL-MECHANICS.md) first for that workflow, invocation settings, and runtime differences.

## Behavioral testing

Match testing to the change. Assess what it affects, how much it alters behavior, and what could go wrong if it is mistaken.

| Risk | Typical changes | Verification |
| --- | --- | --- |
| **High** | Approval, safety, or data-handling rules; permission to edit, run, or send; a new skill; a change several skills rely on | Run [skill-evals](../skill-evals/SKILL.md) for the agreed behavior and the behavior to preserve |
| **Moderate** | What one skill does, when it starts, or what it returns | Try the changed behavior on a realistic request in an affected tool |
| **Low** | Wording, formatting, links, or paths that keep the same meaning | Run `.venv/bin/python scripts/check-harness.py` in the development repository |

Judge the effect, not the length of the edit or the name of the skill. When two levels seem to fit, use the higher one. Run the harness check for every level. Apply the same assessment to global instructions.

Report the level, the reason for it, and what passed, failed, was blocked, or was left untested. Include the evidence for any failure.

## Context pointers

When linking to guidance, say what it covers and when to read it. Use one trigger for each distinct situation that calls for the guidance.

If agents repeatedly miss required guidance, first check that the pointer is visible at the decision and clearly states when to follow it. If they still miss it, put the essential instruction at the decision point and leave supporting detail in the linked document.

## Steps and completion criteria

Put workflow steps in the order the agent should take them. Put the rule or check that governs an action beside that step. Link to detailed reference material where the agent needs it. Organize documents used only for lookup by topic.

State what must be true before the agent advances, hands off, or reports completion. Name the evidence to check and specify the full set when coverage matters. If a required check fails or is blocked, say whether to stop, retry, or ask the user.

Keep a workflow together when the same agent carries it through. Split it at a checkpoint only when the next stage has its own trigger, owner, or completion check.

## Wording

Use familiar terms and give each recurring concept one name. Use that name in the trigger, the instructions, and the completion report so readers can follow the same requirement throughout.

Tell the agent what to do in the situation it will encounter. For a hard boundary, state the restriction and what to do when it applies. For example, wait for approval before editing files. While waiting, keep the work read-only.

## Pruning

Keep each rule in one authoritative place. Point to the source for facts the agent can check directly, such as command options or runtime settings. Keep the reasons, exceptions, and checks that source cannot explain.

Keep always-loaded guidance short. Move details needed only for specific tasks into a linked reference. If readers need the same detail on most runs, keep it where they use it. Each extra file adds a lookup.

Cut repetition and background that serve no decision, action, or check. Before removing a line that may affect behavior, name the behavior it protects. If the effect is unclear and the behavior matters, test the change before making it final.
