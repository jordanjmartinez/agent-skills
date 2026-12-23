---
name: code-review
description: Review uncommitted changes, a feature, branch, commit, or pull request for Standards and Requirements.
---

# Code Review

Review the selected changes along two axes.

- **Standards** covers applicable coding standards, maintainability, and concrete correctness and security defects.
- **Requirements** covers the agreed scope, behavior, and implementation constraints.

Keep the review read-only. Present findings for the user to decide on corrections. Obtain separate authorization for verification that requires executing code.

### 1. Establish the review scope

State one review scope before inspecting changes or assigning reviewers. If the user gives no comparison target, review staged, unstaged, and relevant untracked changes. Ask when the intended scope is ambiguous. Confirm that any supplied reference resolves and that the selected scope contains changes before proceeding.

- **Working changes.** Use `git --no-optional-locks status --short`, `git diff HEAD`, and `git ls-files --others --exclude-standard`. Read relevant untracked files directly.
- **Changes since a merge base.** Verify the reference with `git rev-parse <ref>`, inspect `git diff <ref>...HEAD`, and read `git log <ref>..HEAD --oneline` for commit context.
- **Single commit or pull request.** Establish and use the actual comparison range for the request.

### 2. Identify requirements sources

Look for applicable requirements in this order.

1. Requirements and acceptance criteria supplied by the user.
2. Approved approaches established in the conversation, and any written source the user designates for the review, such as an assigned issue.
3. Issues referenced in the reviewed commits, using an available and authorized tracker.
4. Matching requirements documentation in the repository, such as under `docs/`.

Confirm that each source applies to the selected changes. Use only agreed commitments as review criteria. When an issue is the source, record its acceptance criteria, blocking dependencies, applicable parent requirements, implementation constraints, and explicit exclusions. Keep work the issue defers outside the review scope.

If sources conflict, identify the conflict, seek clarification where needed, and continue the undisputed review. If no agreed requirements are available, continue Standards and report **No agreed requirements available** under Requirements. Ask where to find a source if one may exist.

### 3. Identify standards sources

Read the global [coding standards](../../CODING-STANDARDS.md) at `~/.agents/CODING-STANDARDS.md`.

Check repository and directory instructions scoped to the changed files, including applicable `AGENTS.md`, `CLAUDE.md`, and `copilot-instructions.md`. Include `CODING_STANDARDS.md`, `CODING-STANDARDS.md`, and `CONTRIBUTING.md` when they exist and apply. Consider relevant project documentation, existing code patterns, and linter, formatter, and type-checker configuration.

Apply mandatory organizational, security, and repository requirements. Follow applicable repository-specific standards over general coding preferences. Distinguish mandatory rules from established conventions and reviewer judgment. Flag consequential conflicts between sources. Treat a rule as covered by automation only when there is evidence the tool enforced it on the reviewed scope. Report any expected source you could not access.

Use the full [Fowler smell baseline](references/SMELL-BASELINE.md) for every Standards review, including when the repository has no documented standards.

### 4. Conduct the review

For a direct review, apply the inspection method, severity definitions, and finding format in the [reviewer definition](../../agents/code-reviewer/AGENT.md). Read the full Fowler baseline when reviewing Standards.

Delegate within the authorized scope when a reviewer can answer a distinct question. Honor the user's opt-out. For an independent pass, use a fresh reviewer without inherited conversation. Assign Standards, Requirements, or both against the same review scope. Run distinct assignments in parallel when practical.

Give each reviewer the information needed for its assignment. Refer to the reviewer definition for standing instructions instead of restating them in the brief.

- Assigned axes, agreed scope, relevant commits, relevant untracked files, and the diff itself or a readable file that contains it. Reviewers may be unable to run Git.
- Applicable sources or excerpts, factual verification results and their provenance, and known gaps or conflicts.
- For Standards, the full Fowler baseline or an accessible copy, applicable coding standards and repository instructions, and evidence of automated enforcement.
- For Requirements, the applicable agreed commitments, acceptance criteria, constraints, dependencies, parent requirements, and exclusions.

Confirm the reviewer can access the material and state the read-only boundary. For an independent review, leave out author reasoning and prior conclusions. The coordinating agent performs separately authorized verification and supplies the results.

Give reviewers only the evidence and read-only access needed for the assignment. When data, policy, or possible side effects require enforced containment, verify those controls before granting access. Use permitted sanitized evidence where suitable. If required controls are unavailable, keep that work with the main agent within its existing authorization and policy limits. Describe technical restrictions only when verified in the active runtime.

Confirm that each reviewer completed the assignment and returned usable findings. If a reviewer fails, follow the independent review rule in the global instructions. If delegation is unnecessary, unavailable, or declined, review directly. Report any limits on independence or coverage.

### 5. Report findings

Corroborate material findings against the changes and applicable sources. Deduplicate within each axis and rank each axis independently. Report under separate **Standards** and **Requirements** headings. Name the sources consulted and give each supported finding in the reviewer's evidence format. State when an axis has no findings or could not be completed. Keep unresolved disagreements and uncertain findings separate.

Summarize the finding count and highest-impact issue for each axis, the verification evidence reviewed, and any limits on evidence, coverage, or independence.

Leave correction and merge decisions with the user. If a security concern warrants deeper assessment, state the open question and suggest [`security-hardening`](../security-hardening/SKILL.md) for separate authorization.
