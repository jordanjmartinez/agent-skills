# Local instructions

Read this when onboarding found something worth saving. Notes are for the user's
own agents and stay out of commits.

## Choose where the note goes

Check these first:

- Tracked agent instructions: `git ls-files`, including nested files and `.github/`.
- An `AGENTS.md` on another fetched branch: `git log --all --oneline -- AGENTS.md`.
- A personal note already on disk, such as an untracked `AGENTS.md` or
  `CLAUDE.local.md`. List the files, because `git status` leaves out hidden ones.
- Repository or employer policy on AI tools and local files. If policy forbids a
  local file, keep the note in chat. If you find no policy, do not assume
  permission. Ask the user to confirm it as part of the approval below.

| What you found | What to offer |
| --- | --- |
| No agent instructions | Create a local `AGENTS.md` and hide it from Git |
| A personal note already on disk | Add to it, keep its existing text, and hide it if it is not already hidden |
| Tracked agent instructions, here or on another branch | Leave them unchanged and offer the local alternative below |
| A folder that is not a Git repository | Create `AGENTS.md` and skip the Git steps |

When a fact would help everyone who uses the repository, say so. Edit a tracked
instruction file only if the user asks for that shared change.

### Local alternatives beside tracked instructions

Offer the one that fits the agent the user will work with. If that is unclear,
ask. These were checked against vendor documentation on 2026-12-22, so confirm
the behavior in the installed version.

| Agent | Local alternative |
| --- | --- |
| Claude Code | `CLAUDE.local.md` at the root, hidden from Git. It makes Claude Code stop reading `AGENTS.md` on its own, so when the repository has a tracked `AGENTS.md` and no `CLAUDE.md`, make `@AGENTS.md` its first line. |
| Codex | A local `AGENTS.md`, if only other tools' files are tracked. If `AGENTS.md` is tracked, keep the note in chat, because `AGENTS.override.md` replaces the team's file instead of adding to it. |
| Copilot CLI | An `AGENTS.md` in a folder outside the repository, with `COPILOT_CUSTOM_INSTRUCTIONS_DIRS` pointing to that folder for this repository only. |

## Ask for approval

Show the file path, the exact text, and the line to add to `.git/info/exclude`.
One approval can cover all three. Unless a policy already settles it, ask the
user to confirm that their team and employer allow local agent files. Tell the
user about these limits:

- The file exists only in this copy of the repository.
- If a teammate later commits a file with the same name, a pull can replace the
  hidden one without warning. `git clean -x` can delete it too. Suggest a backup
  if the notes would be hard to recreate.

## Apply and verify

Replace `AGENTS.md` below with the approved file name.

1. Repeat the checks above. If the result changed, stop and ask again.
2. Write the approved text and keep anything already in the file.
3. Add `/AGENTS.md` to the file shown by `git rev-parse --git-path info/exclude`,
   unless it is already listed. Leave `.gitignore` alone because the team shares it.
4. Confirm all three results:
   - `git ls-files --error-unmatch AGENTS.md` fails, so the file is untracked.
   - `git check-ignore -v AGENTS.md` names the exclude line, so it is ignored.
   - `git status --short` shows no new entry.

If a check fails, report which one and do not describe the file as private.
