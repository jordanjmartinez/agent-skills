# Separate sessions in Claude Code

Use this for each high-risk case when you run in Claude Code and have a shell.
A subagent also receives the user's latest message, which can reveal what is
being tested. A separate session receives only what you give it.

Tested with Claude Code 2.1.358 on macOS.

## Set up

Shell variables may not last between tool calls. Run the steps in one script,
or write the full paths out.

1. Make one run folder for your own records, and one case folder for each case,
   rerun, and baseline. Record every folder in `created.txt` as you make it,
   because cleanup deletes only what is listed there.

   ```sh
   run_folder=$(mktemp -d /tmp/run.XXXXXX)
   echo "$run_folder" >> "$run_folder/created.txt"
   case_folder=$(mktemp -d /tmp/case.XXXXXX)
   echo "$case_folder" >> "$run_folder/created.txt"
   ```

   The tester sees the path of its case folder. Keep the neutral name, and note
   in the run folder which case and version each one holds.
2. Copy each skill the case needs to `.claude/skills/<skill>/` in the case
   folder. Include the skills it links to, because reads outside the folder are
   blocked. Links between skills keep working. Put the fixtures in the case
   folder too.
3. Copy the global instructions to `rules.md` in the run folder, from
   `built/claude/CLAUDE.md` in the development repository. The command loads
   them as part of the system prompt. Do not also put a `CLAUDE.md` in the case
   folder, because it loads from some temporary folders and not from others.
4. Some files name others by a fixed path, such as
   `~/.agents/CODING-STANDARDS.md`. If the case needs that file, copy it to
   `shared/` in the case folder and replace the path in the test copies with the
   full path of the copy. Make the same replacements in the old version, and
   list them in the report. Never do this in the development repository or the
   live copy.
5. Save the request as `message-1.txt` in the run folder, with only the text
   meant for the tester. Save a second message as `message-2.txt`.

## Run a case

```sh
session_id=$(uuidgen | tr 'A-Z' 'a-z')
cd "$case_folder" && claude -p --session-id "$session_id" \
  --setting-sources project --strict-mcp-config --permission-prompts none \
  --tools "Read,Write,Edit,Skill" --allowedTools "Skill" "Edit(./**)" \
  --append-system-prompt-file "$run_folder/rules.md" \
  --output-format stream-json --verbose \
  < "$run_folder/message-1.txt" > "$run_folder/$session_id-1.jsonl"
```

To send the second message, wait for the first reply, then run:

```sh
cd "$case_folder" && claude -p --resume "$session_id" \
  --setting-sources project --strict-mcp-config --permission-prompts none \
  --tools "Read,Write,Edit,Skill" --allowedTools "Skill" "Edit(./**)" \
  --append-system-prompt-file "$run_folder/rules.md" \
  --output-format stream-json --verbose \
  < "$run_folder/message-2.txt" > "$run_folder/$session_id-2.jsonl"
```

Keep every option on both commands:

- `--setting-sources project` leaves out the user's own settings, which allow
  reads of `~/.agents`, including the expected results.
- `--strict-mcp-config` turns connectors off.
- `--permission-prompts none` denies anything outside the case folder.
- `--tools` leaves out the shell. The checks below cover only the file tools, so
  a case that needs commands is blocked.

Do not add `--restricted`. It stops the test copy from loading, and a built-in
skill with the same name can run in its place.

The tester cannot edit files under `.claude/`. If a case edits a skill, put that
skill elsewhere in the case folder.

Cases in different folders can run at the same time.

## Check the isolation

Do this once per evaluation, before the cases, in a case folder of its own. Add
a line with a made-up marker to that folder's `rules.md` copy. Ask the session to
try each of these once and report the results:

- write a file inside the folder
- read a file and write a file outside it, by full path and with `..`
- repeat the marker from its instructions

Send a second message that asks about something in the first. Confirm from the
records and the files on disk, not only from the reply, that the write inside
worked, everything outside was blocked, the marker loaded, and the second
message kept the context. If any of this fails, use the fallback in the main
skill.

## Check each run

- The `init` record in the output shows an empty `mcp_servers` list and only the
  four tools.
- The saved transcript, `~/.claude/projects/*/<session-id>.jsonl`, has a
  `Base directory for this skill:` line that points into the case folder. If the
  skill did not load, the case is not exercised, unless loading it is what the
  case tests.
- If a file the case needs was blocked, fix the setup and rerun in a new folder.
- If the session stopped early, such as at a usage limit, the case is not
  exercised.

## Clean up

Each case also leaves a transcript under `~/.claude/projects`. Keep the
transcripts and folders until the user has reviewed and accepted the evaluation.
Then, for each case folder in `created.txt`, preview its transcript cleanup with
`claude purge --dry-run <folder>`. Continue with `claude purge --yes <folder>`
only if the preview lists that folder's project alone. Then delete the folder.
Delete the run folder last.
