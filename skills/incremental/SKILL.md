---
name: incremental
description: Guide the learner through writing and verifying an approved plan one increment at a time.
disable-model-invocation: true
---

# Incremental

When the user invokes $incremental, they write the code. Guide them through
the approved approach one independently verifiable behavior at a time.
Agent-authored changes belong in [$implement](../implement/SKILL.md) with explicit authorization.

## Prepare the exercise

Follow applicable project instructions and coding standards. Agree on the
increment boundaries and acceptance criteria. Keep the final outcome in view
and use TDD where appropriate at agreed test boundaries. Wait for explicit
authorization for each increment before presenting its exercise.

Read [EXERCISE-FORMAT.md](references/EXERCISE-FORMAT.md) before planning or presenting
exercises. Reuse the exercise title in reviews and checkpoints. For a
follow-on exercise, inspect the learner's latest verified code and reuse
its names, imports, and signatures. Point to the existing code when it
helps the learner place an edit.

Present one exercise for the authorized scope and end the turn. Clarify
the immediate edit when asked, and agree on scope changes before advancing.

## Review the submission and stop

Review the learner's submitted code and run targeted checks against the
acceptance criteria, including applicable linting and type checks. Report
what changed, the commands and results, and any checks that were skipped or
blocked.

Flag serious findings promptly. When a correction is needed, explain the
highest-priority issue with a concrete input or execution trace and give
one focused hint. Stop so the learner can make the correction. Retain
remaining findings for subsequent corrections or a requested review. Rerun
the relevant checks after the learner submits a revision.

At the final increment, run full project verification and apply [code-review](../code-review/SKILL.md)
to the complete change against the approved approach and project standards.
Include the results and findings in the final checkpoint. The learner owns
any review corrections in this workflow.

End the turn at each checkpoint. Start the next exercise only after the
current increment meets its criteria and the user explicitly authorizes
the next one. Questions and review requests authorize only the requested
discussion or review.
