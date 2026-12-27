# Skill mechanics

## Invocation

Use automatic discovery when a matching request should start the workflow without the user naming the skill. Write a short description that names those requests. Require explicit invocation when the user should choose to start the workflow. Give manual skills a short description that explains what they do.

For a shared skill that requires explicit invocation, set both of these options.

- Codex uses `policy.allow_implicit_invocation: false` in `agents/openai.yaml`.
- Claude Code and Copilot CLI use `disable-model-invocation: true` in `SKILL.md` frontmatter.

In each affected runtime, verify that the skill is available when named and that a matching request which leaves the skill unnamed follows the intended invocation policy. Reading a skill for routing is a separate step. Authorization for its actions still comes from the user and applicable instructions.

## Where to make a change

The harness has two copies. Make every lasting change in the development repository, `~/Developer/agent-skills`. Every runtime reads the live copy, `~/.agents`, which changes only when the user runs `~/.agents/update.sh`. Do not edit the live copy, because that command stops when it finds edits there.

1. Edit the source in the development repository: `skills/`, `agents/`, `instructions/`, `settings/`, `evals/`, or `CODING-STANDARDS.md`. If this Mac has no development repository, offer to set one up from "Edit on another Mac" in the README, and wait for the answer.
2. After a change to `agents/` or `instructions/`, run `.venv/bin/python scripts/build.py`. It writes the files under `built/`, which are never edited by hand.
3. Run `.venv/bin/python scripts/check-harness.py`.
4. Tell the user that the change goes live after a commit, a push, and `~/.agents/update.sh`. Each of those needs their authorization. The repository is public, so keep private details out of it. After the update, step 5 checks the installed skills.
5. Before `update.sh`, note the live commit. Afterward, list the skills whose folders changed since then, and smoke test each one rated moderate or high risk:
   - Run it once by its real command, in a new session and an empty temporary folder, with a request that changes nothing outside that folder. For a manual-only skill, give the user the exact line to run and ask for the reply.
   - Confirm that the installed copy loaded and that the reply follows it.
   - Report the result for each skill, and any skill or host not tested, with the reason.
   - If one fails, tell the user and fix it in the development repository, not the live copy.

Temporary files that a skill creates while it runs, such as `~/.agents/evals/.assigned-workspace`, stay where that skill puts them.

## Shared skills and runtime exceptions

The coding standards are a single file in `~/.agents` that every runtime reads. Keep settings in the relevant runtime. Use a local skill override only when behavior intentionally differs. Copilot CLI prefers a same-named skill under `~/.copilot/skills` over the shared copy. Keep retired skills outside active discovery roots.

Codex and Copilot CLI read `~/.agents/skills` directly. Claude Code reads `~/.claude/skills`, where `~/.agents/update.sh` adds a link for each new shared skill and removes the link of a retired one.

Use `$skill-name` in Codex and `/skill-name` in Claude Code and Copilot CLI. When changing a shared skill or a local override, confirm which copy each affected runtime loads.

## When to split a skill

Use a companion file for material the current workflow reads on demand. Split out a skill when the work needs its own invocation trigger or must run in a separate context, such as an independent evaluation.

When a router recommends a skill that requires explicit invocation, name the skill and leave the decision to run it with the user.
