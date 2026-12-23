---
name: review-for-agents
description: Conduct a retrospective on an engineering session and identify improvements to the coding agent's environment, instructions, tooling, and workflows.
disable-model-invocation: true
---

# Review for Agents

The user has asked for a **retrospective**. You are suggesting improvements to the coding agent's **environment** to improve future runs.

## Steps

1. Load and apply the [`writing-for-agents`](../writing-for-agents/SKILL.md) skill for the writing style guide.

2. Read the primary sources for the session the user specifies. This may mean searching through session logs on this machine. If the user doesn't specify a session, default to the current one.

3. Look for candidates for improvement in these categories.

- **Navigation**: how easy was it for the agent to find the right files? Are there hidden dependencies between files? Would a **navigation pointer** make it easier? _Use when_ the session took a long time to find a piece of information.

- **Automated checks**: connect each proposal to an observed error or material recurring risk. Check existing lint, tests, hooks, or CI to see whether the useful check already exists or failed to run.

- **Coding standards**: identify the specific issue a reviewer missed. Reuse a proportionate deterministic check for a mechanical rule when it would catch the problem. Use the applicable coding standards for engineering judgment.

- **Global instructions**: are there any steering instructions that should be moved to coding standards (or automated checks) instead? _Use when_ the `AGENTS.md`, `CLAUDE.md`, or `copilot-instructions.md` file is particularly large - in the repo OR the user's global scope.

- **Tool economy**: did the agent make expensive tool calls that could be streamlined? Is there any custom tooling (CLI's, MCP's) that is particularly token-inefficient? _Use when_ the agent made an expensive tool call.

- **No-ops**: look for instructions in steering files that don't modify the agent's behavior. _Use when_ the steering files are large and unwieldy.

- **Information access**: look for opportunities to increase the agent's access to information. Teeing dev server logs, readonly access to third-party services. _Use when_ a crucial piece of information was not available to the agent.

4. Present these candidates to the user, in order of severity.

## Reference

### Files

You have access to several files:

- `CLAUDE.md`/`AGENTS.md`/`copilot-instructions.md`: these files provide standing instructions to agents within their supported scope. They should be used incredibly sparingly, usually only for **navigation pointers** to other files.

- Coding standards: use the file named by the current runtime's standing instructions. Read it at the points those instructions require.

- Docs: use docs as reference files, pointed to by other files. Look for existing docs before writing new ones.

- Skills: use skills for docs (since their description goes into the agent's context window), or for user-invoked commands. Follow the advice in the [`writing-for-agents`](../writing-for-agents/SKILL.md) skill.

