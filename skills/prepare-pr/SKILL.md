---
name: prepare-pr
description: "Use when writing a PR body."
metadata:
  credits:
    skill: show-me
    author: Dex Horthy
    organisation: Humanlayer
    url: "https://github.com/humanlayer/skills/blob/main/plugins/show-me/skills/show-me/SKILL.md"
---

# Pull Request

Follow the repository's pull request template and contribution requirements.
Use the default template below when the repository has no pull request template.

```markdown
## Summary

<diagram, diff-sketch, or tree>

## Validation

- **Before:** <screenshot/output/failing test run>
  **After:** <screenshot/output/passing test run>

## Risk and Impact

**Reversibility:** <Reversible / Difficult to Reverse / Irreversible>

<optional: reason for the reversibility rating>

**Potential Impact:** <one concise sentence naming affected systems, services, or users and what could happen>

**Rollback or Recovery Plan:** <include for high-risk changes or a rating of Difficult to Reverse or Irreversible>
```

## Sections

Use the user's domain language from `GLOSSARY.md` if it exists.

### Summary

Pick the smallest view that makes the key point clear.

- Show logic or an algorithm as pseudocode.
- Show runtime control flow as a call tree.
- Show UI structure as a component tree, including state and module boundaries that matter.
- Show file responsibility or a broad refactor as a shallow file tree.
- Show component interaction, control flow, or data flow with Mermaid.
- Use `diff` when the point is what changes and the surrounding shape already exists. Match the diff shape to the topic.
- Show the whole block when most of it is new, when omitted context would hide ownership or order, or when the user needs a copyable target shape.

For a component change:

```diff
 <SessionPage>
   useSessionEvents()
   <SessionToolbar>
+    <RunSkillButton />
   <SessionTimeline>
+    <SkillResultCard />
```

#### Guidance

Place each visual next to the short text it supports. Keep only the calls, files, props, states, and boundaries needed to answer the user's current question or the options to resolve the current discussion point.

### Validation

Concrete evidence that the change works. Show a before and after.

Prefer screenshots for visual changes when the environment supports them.

Use test results or console output to show what happened. Show the exact test
that previously failed and now passes, using pseudocode where appropriate.

If before or after evidence is unavailable, state that explicitly.

### Risk and Impact

Assess reversibility based on what it takes to restore the prior state of affected systems or services.

- **Reversible** means the prior state can be restored through a straightforward, reliable rollback.
- **Difficult to Reverse** means restoring the prior state is possible but requires significant time, effort, or coordination.
- **Irreversible** means the change prevents restoration of the prior state.

In one concise sentence, name the systems, services, or users that could be affected and describe what could happen.

Consider:

- Production infrastructure
- Network and firewall configuration
- Authentication and authorization
- API consumers and integrations
- Persistent data and database migrations
- Security controls and permissions
- End users and dependent systems

Do not assume that reverting a Git commit reverses external side effects or persistent data changes.

For high-risk changes and changes rated Difficult to Reverse or Irreversible, include a concise rollback or recovery plan. If no reliable rollback exists, state that explicitly and describe any feasible recovery.

## Final Checks

Before presenting the PR body:

- Confirm the summary accurately reflects the actual Git diff.
- Confirm the validation evidence supports the claimed behavior.
- Respect the repository's existing pull request template and contribution requirements.

Applying any edit to an existing pull request requires explicit user authorization.
