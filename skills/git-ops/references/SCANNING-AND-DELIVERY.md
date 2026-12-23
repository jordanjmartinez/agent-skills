# Scanning and Delivery

## Scanner and hook setup

Inspect repository-approved scanners, configuration, allowlists, baselines,
hooks (including `core.hooksPath`), pre-commit configuration, and CI. Verify
what actually runs, its scope, and how it fails. Inspect untrusted scripts
before execution. Keep code and findings local unless external transmission
is explicitly authorized. Installation, dependency downloads, or hook
configuration are separate, explicitly authorized work.

An approved Gitleaks pre-commit hook can check staged changes. Reuse existing
hook frameworks and preserve existing hooks. Check outgoing history and use
repository CI independently of local hooks.

## Run and validate a scan

Check the installed scanner's version and command help, then use the approved
configuration. These examples use Gitleaks at the repository root. Replace
placeholders with verified values before running a command.

| Purpose | Scope and example |
| --- | --- |
| Prospective additions | Relevant working files, including untracked candidates. `gitleaks dir --redact=100 path/to/scope` |
| Commit preparation | Staged changes. `gitleaks git --pre-commit --staged --redact=100 .` |
| Push preparation | Verified outgoing range. `gitleaks git --redact=100 --log-opts="<base>..<tip>" .` |
| Historical exposure | Explicitly agreed refs. Use `gitleaks git` with corresponding `--log-opts`. |

Full redaction is a scanner setting. Sanitize stdout, stderr, and any report
before surfacing them, including non-secret context, filenames, and identifiers.
Record only sanitized finding metadata. Preserve the original exit status
through any output processing and check that the scan completed on the
intended scope. Review effective configuration, baselines, and allowlists.
Check for skipped files, binary and size limits, exclusions, shallow or
missing history, and failed or interrupted execution. Zero findings is a clean
result only for the scope that completed. With manual-only coverage, state
that the automated scanner was unavailable. Record findings and errors when
both occur.

## Inspect the actual index

Use NUL-delimited Git output for programmatic path handling. Compare the
staged diff with the approved path and hunk plan, including partial staging,
deletions, and renames. Use `git add --` with exact quoted paths or
`git add -p --` for hunk selection when authorized. Broad staging is suitable
only when every addition, change, and deletion in its scope has been reviewed.
For authorized removal from the index while preserving the working copy, use
`git rm --cached -- path/to/file`. An ignore rule alone leaves both the index
and history intact.

A staged diff scan covers changed content. When complete file coverage is
needed, use an approved local mechanism that reads the indexed versions
rather than the working copies. Keep the bytes out of the transcript and
preserve the original files. Report any limits of that scan. Sanitize output
from `git diff --cached --check` as well.

For example, hash the NUL-delimited index manifest from
`git ls-files --stage -z` without printing it. Verify that Git completed
successfully before using its digest. Capture the identity before and after
verification and recheck it immediately before committing. After the commit,
compare its tree entries with the verified index entries, including modes and
object IDs. If hooks or concurrent activity changed what landed, stop further
delivery and report the mismatch. Any amend or reset requires separate
authorization.

## Establish the outgoing history

Verify the actual push destination and ref updates without printing
credential-bearing URLs. Identify the commits outgoing for each destination
ref from verified destination state and the intended local tip. An existing
remote ref with a known tip can use that tip as the range base. For a new ref,
establish the relevant history from the actual destination's known refs.
Avoid choosing a base from the branch name or an unverified tracking ref.

Check that the local object history and effective scanner options cover the
commits in scope, including merge changes. Use an approved scan method that
covers any gaps in patch-based history scanning, or report the gap. If history
is shallow, destination state is uncertain, or needed commits are missing,
resolve coverage before treating the scan as complete. Fetch or broaden the
audit only when authorized. Recheck the destination, refs, and outgoing range
immediately before pushing. If any changed, repeat the affected checks.
