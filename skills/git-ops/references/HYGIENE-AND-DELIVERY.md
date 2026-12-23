# Hygiene and Delivery

Default to read-only inspection. Obtain explicit authorization for ignore-rule
edits, staging or unstaging, and index removal. Staging authority does not extend
to committing or pushing. Leave application code unchanged.

## 1. Inspect repository state

Establish the root, branch, index, and working-tree state. Start with metadata.

```bash
git rev-parse --show-toplevel
git branch --show-current
git --no-optional-locks status --short --untracked-files=all
git diff --stat
git diff --cached --stat
```

Distinguish staged and unstaged changes, including partially staged files,
renames, deletions, and pre-existing work. Sanitize paths, diffs, remote URLs,
and scanner output before they reach the tool transcript. Report finding
metadata without matching lines or sensitive identifiers. If safe inspection
is unavailable, report the gap.

## 2. Verify ignore rules and tracked content

Check repository, local, and global ignore rules, including negations and
intended exceptions.

```bash
git check-ignore -v --no-index -- path/to/candidate
git ls-files -ci --exclude-standard
```

Review the tracked-file inventory and relevant contents, including unchanged
files. The second command identifies tracked paths that match ignore rules.
Prefer narrow shared rules and local personal exclusions. Check that examples
and fixtures use synthetic or sanitized data, and distinguish shared project
instructions from private profiles, credentials, and session artifacts.

Adding an ignore rule leaves tracked content and historical copies in place.
For exposed credentials, preserve evidence and recommend rotation or
revocation and organizational incident response. History remediation requires
separate authorization.

## 3. Scan for secrets and review confidential content

Read the applicable sections of [Scanning and Delivery](SCANNING-AND-DELIVERY.md)
before scanning, diagnosing a scan gap, or verifying commit or push readiness.

Prefer a repository-approved local scanner, with Gitleaks as the fallback when
available and permitted. Scan relevant working files including untracked
candidates, the actual index before each commit, and the exact outgoing history
before each push, including secrets introduced and later deleted. Use explicitly
agreed refs for historical investigations. Scan complete index versions when
staged-diff coverage is insufficient. Review confidential content that patterns
can miss, such as customer data, logs, and infrastructure details.

Verify actual completion, scope, effective rules, exclusions, and coverage.
Distinguish unavailable, incomplete or failed, findings detected, and completed
with no findings. Report findings even if scanning also failed. Keep output
fully redacted and preserve the scanner's exit status. Never silently suppress
findings, weaken rules, or change exit behavior.

Block commits and pushes while suspected exposures remain unresolved. If scanning
is missing or incomplete, identify the gap and pause delivery pending explicit
agreement on an acceptable verification path. Approval alone does not resolve
an exposure or permit bypassing checks.

## 4. Organize logical commits

When the user requests a checkpoint or a commit plan, group changes by
engineering purpose. Keep related implementation, tests, and docs together.
Each commit should represent one coherent change that can be reviewed and
verified on its own. Keep unrelated changes separate and avoid broken
intermediate states.

Use exact staging paths and stage by hunk for mixed-purpose files. Preserve
existing staged work. If the index includes unrelated changes and a commit
would include them, report the overlap and get authorization for a safe way
to isolate the intended content before committing.

Follow repository commit-message conventions. Use a specific subject and
explain the reason in the body when the reasoning is not obvious from the
diff. Use a type prefix such as `fix:` or `feat:` when the repository uses
that convention.

## 5. Verify delivery

Before each authorized commit, compare the actual index with the approved file
and hunk plan. Inspect it safely and rerun staged scanning and relevant
repository checks. Make sure checks support the content being committed,
especially when unstaged edits could affect the result. Report failing checks
or hooks without bypassing them.

Record the index identity before and after verification and compare it again
immediately before committing. If it changed, repeat verification and obtain
updated approval for any scope change. Use commit options that commit only the
verified index.

Check that the resulting commit matches the verified index, including after
hooks run. Stop further delivery on a mismatch. Before an authorized push,
revalidate the actual destination, refs, and outgoing commits and scan that
history. If the scope changes, repeat verification for the new scope.

Report blockers first, then scanner/version, scope, rules and exclusions,
outcome and gaps, proposed ignore or tracked-file actions, logical commit
groups, and delivery readiness as applicable.
