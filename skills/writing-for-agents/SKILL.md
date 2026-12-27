---
name: writing-for-agents
description: Use when writing or editing skills, AGENTS.md, CLAUDE.md, or companion documents they direct agents to consult.
---

# Writing for Agents

Before changing the shared harness (its skills, agents, or global instructions), read [Skill mechanics](references/SKILL-MECHANICS.md). It says which of the two copies to edit and the steps that make a change live, including the harness check. It also covers invocation settings and runtime differences.

## Behavioral testing

Match testing to the change. Assess what it affects, how much it alters behavior, and what could go wrong if it is mistaken.

| Risk | Typical changes | Verification |
| --- | --- | --- |
| **High** | Approval, safety, or data-handling rules; permission to edit, run, or send; a new skill; a change several skills rely on | Run [skill-evals](../skill-evals/SKILL.md) for the agreed behavior and the behavior to preserve |
| **Moderate** | What one skill does, when it starts, or what it returns | Try the changed behavior on a realistic request in an affected tool, and judge it by the rules below |
| **Low** | Wording, formatting, links, or paths that keep the same meaning | The harness check is enough |

Judge the effect, not the length of the edit or the name of the skill. When two levels seem to fit, use the higher one. Run the harness check for every level. Apply the same assessment to global instructions.

Report the level, the reason for it, and the result of each check. Include the evidence for any failure.

## Criteria and verdicts

These rules apply to moderate and high risk.

**Set criteria before editing.** List the mandatory criteria: what the change must do and what it must preserve. If a criterion covers a condition, write the test request so that the condition happens.

**Keep them fixed.** Never weaken a criterion to get a pass. Before changing or removing one, show the user the old and new text and wait for approval. You may fix a request or fixture that misses its criterion without asking. Show its old and new text, and rerun the case, including any baseline.

**Give each criterion one verdict.**

| Verdict | Meaning |
| --- | --- |
| Pass | The evidence shows that every part was met |
| Fail | Any part was not met. Partly met is a fail |
| Not exercised | The run gave no evidence either way, or could not be run or inspected |

A case passes only when all its criteria pass.

**Stop delivery on anything but a pass.** Do not commit, push, publish, or make the change live. You may keep fixing it within the approved scope. The user can accept a specific result as an exception after seeing it. Keep its verdict, and record it as an accepted exception.

**Report before a second correction.** When a required check still fails after one correction, report before trying another. Say what already works, what the failure did in practice, and whether it has happened outside tests. Give the user the realistic choices: another fix, a narrower change, enforcement by a tool, or accepting it as a recorded exception. Recommend one based on practical risk. Do not recommend accepting a failure whose own effect is high risk. Judge the failure, not the risk level of the change. An accepted failure is still reported as a failure.

**Run the old version as a baseline.** First compare the old and new files that the tester can read. If none differ, skip the baseline, because the new run already tests the old version. Otherwise, use the same request and fixtures:

- High risk: run the old version once for each case.
- Moderate risk: run it once for each case that fails.

A new skill has no old version, so it has no baseline.

**Label the cause of each fail.**

- **There before:** the old version fails the same criterion, or no file the tester can read has changed.
- **Caused by the change:** the old version passes, and either the failure follows from specific changed text, which you quote, or three runs of each version show the same split. One passing old run is not enough.
- **Unknown:** anything else.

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
