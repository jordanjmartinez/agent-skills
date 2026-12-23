# Calling test-engineer

These rules are for the main agent when `implement` or `debug` points here,
or when the user asks for test-engineer. The main agent owns verification
throughout.

## Decide whether to call it

- **High risk under the global instructions.** Call it, unless the user
  opted out.
- **Shared code, or tests that might not catch a failure.** Decide whether
  an independent check would help, and tell the user what you decided and
  why. For example, a test may run a rule audit but check only that it
  finishes without an error.
- **The user asks for it.** Call it.
- **Anything else.** Do not call it. When a needed test is simply missing,
  write it yourself.

Do not call it while the user is working through `incremental`, even if
`debug` is used along the way.

From `implement`, ask it to check the tests. From `debug`, call it only
after the user approves a fix, and ask for the regression test. That test
replaces a separate check.

## Prepare

1. Record the HEAD commit, Git status, the diff against HEAD, and a checksum
   of each untracked file. Outside Git, record a checksum of each project
   file. Keep the record outside the project.
2. Start a fresh test-engineer without the conversation. Give it the agreed
   behavior and test boundary, the relevant files, existing test results,
   the project's test command, and the applicable standards.
3. If it will write a test, name the exact test files. For a regression
   test, describe the symptom and leave out the planned fix.
4. Allow only local tests that use no real devices, live services, or real
   credentials. Run any lab or live test yourself after the user approves it.

Make no project edits while it works.

## Use the result

1. After every run, including a failed one, compare the project with your
   record. Ignore test caches. If anything outside the assigned test files
   changed, stop and tell the user. Leave the change in place because it may
   be the user's own work.
2. Read every test it wrote, confirm that it checks the intended behavior,
   and rerun it yourself. For a regression test, confirm that it fails for
   the right reason before you fix the bug.
3. Write the missing tests it reported when they fit the approved plan. Ask
   the user when a requirement is unclear or the work goes beyond the plan.

Call it once per change, apart from the retry allowed by the failed-reviewer
rule in the global instructions. If the retry also fails, follow the rest of
that rule. If you needed a regression test, write it yourself.
