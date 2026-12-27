# Agent Skills

My setup for coding agents: skills, custom agents, and global instructions, kept in one place and shared by Claude Code, Codex, and GitHub Copilot CLI.

One command sets up a new Mac. You choose which agents to set up, and the others are left alone.

## Installation (30-second setup)

You need a Mac with Apple's Command Line Tools. If they are missing, the installer stops and tells you how to get them.

### 1. Pick your agent

<details>
<summary><strong>Claude Code</strong></summary>

```bash
curl -fsSL https://raw.githubusercontent.com/jordanjmartinez/agent-skills/main/install.sh | bash -s -- claude
```

</details>

<details>
<summary><strong>Codex</strong></summary>

```bash
curl -fsSL https://raw.githubusercontent.com/jordanjmartinez/agent-skills/main/install.sh | bash -s -- codex
```

</details>

<details>
<summary><strong>GitHub Copilot CLI</strong></summary>

```bash
curl -fsSL https://raw.githubusercontent.com/jordanjmartinez/agent-skills/main/install.sh | bash -s -- copilot
```

</details>

<details>
<summary><strong>All of them, or a mix</strong></summary>

```bash
curl -fsSL https://raw.githubusercontent.com/jordanjmartinez/agent-skills/main/install.sh | bash -s -- all
```

For a mix, name each one, such as `claude codex`. You can also add another agent later by running its line.

</details>

To read the script before you run it, open [install.sh](./install.sh).

### 2. Restart your agent

Open a new session, and the skills are ready. Not sure where to start? Run `/ask-agent` in Claude Code or Copilot CLI, or `$ask-agent` in Codex. It suggests the skill that fits your situation.

## What it installs

| Folder | What goes in | When |
| --- | --- | --- |
| `~/.agents` | A full copy of this repository, including every skill | Always |
| `~/.claude` | `CLAUDE.md`, custom agents, a link to each skill, and permission rules | With `claude` |
| `~/.codex` | `AGENTS.md` and custom agents | With `codex` |
| `~/.copilot` | `copilot-instructions.md` and custom agents | With `copilot` |

Codex and Copilot CLI read skills straight from `~/.agents/skills`. If either one is already on your Mac, it sees the skills even when you install only for Claude Code.

For Claude Code, the installer adds the rules in [settings/claude.json](./settings/claude.json) to your `~/.claude/settings.json`. They make Claude ask before the usual commands that commit, push, or open or merge a pull request. Your other settings stay as they are. If you delete one of these rules, the next update adds it back.

If you keep an agent's folder somewhere else with `CLAUDE_CONFIG_DIR`, `CODEX_HOME`, or `COPILOT_HOME`, the installer uses that folder. Set the same variable when you update.

### If it stops

The installer never overwrites a file it did not make. If you already have your own `CLAUDE.md`, for example, it stops, changes nothing, and names the file. Move that file somewhere else, then run the same line again.

It also stops at a symbolic link in place of a file or folder it manages, and names the link. Move or remove the link, then run it again. For `settings.json`, put a real copy of the file in its place to keep your other settings.

## Update

```bash
~/.agents/update.sh
```

This gets the newest version and refreshes the agents you installed. It runs only when you run it. It checks the new version first, so a blocked update leaves everything on the old one.

To check that your installed files still match `~/.agents`:

```bash
python3 ~/.agents/scripts/install.py check
```

## Make a change

There are two copies, so a half-finished edit never reaches your agents:

- **Development repository:** `~/Developer/agent-skills`. Edit, test, commit, and push here.
- **Live copy:** `~/.agents`. Your agents read this one. Do not edit it by hand, because edits here block updates.

From the development repository:

```bash
.venv/bin/python scripts/build.py           # after a change to agents/ or instructions/
.venv/bin/python scripts/check-harness.py
git add -A && git commit                    # also runs the check and every test on what you staged
git push
~/.agents/update.sh                         # makes the change live on this Mac
```

The commit hook checks the content you staged, not the files on disk. It does not warn about changes you left unstaged unless a check fails without them.

| Source | What it holds |
| --- | --- |
| `skills/` | One folder per skill |
| `agents/` | Shared instructions for each custom agent, plus settings for each host |
| `instructions/` | Global instructions: `shared.md` for every host, plus additions for one host |
| `settings/` | Permission rules for Claude Code |
| `.claude/` | Claude Code settings for this repository only. They stop it from loading `built/claude/CLAUDE.md` as a second copy of your global instructions |
| `CODING-STANDARDS.md` | The coding standards that every agent reads |
| `built/` | Generated from `agents/` and `instructions/`. Do not edit |
| `evals/` | Saved test cases for skills and agents. See [evals/README.md](./evals/README.md) |

### Edit on another Mac

You need Python 3.11 or newer for this part. Set up a development repository once:

```bash
git clone https://github.com/jordanjmartinez/agent-skills ~/Developer/agent-skills
cd ~/Developer/agent-skills
python3 -m venv .venv
.venv/bin/pip install -r scripts/requirements.txt
git config core.hooksPath hooks
git config user.useConfigOnly true
git config user.name "Your name"
git config user.email "your GitHub noreply address"
```

GitHub lists your noreply address under **Settings > Emails**. Using it keeps your real address out of public commits.

## Make it your own

To change anything, work from your own fork:

1. Fork this repository.
2. Change the address in `install.sh` and in this README to your fork.
3. Install from your fork. If you already installed from here, switch that copy instead:

   ```bash
   git -C ~/.agents remote set-url origin https://github.com/<you>/agent-skills
   ~/.agents/update.sh
   ```

## Credits

Several skills adapt work by [Matt Pocock](https://github.com/mattpocock/skills), [HumanLayer](https://github.com/humanlayer/skills), and [Addy Osmani](https://github.com/addyosmani/agent-skills).
