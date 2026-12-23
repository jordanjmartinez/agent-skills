---
name: code-simplification
description: Use for requested code simplification, making working code easier for its owner to understand, or approved readability and maintainability findings from code-review. Improve working code while preserving its behavior.
---

# Code Simplification

Make working code easy enough for its owner to read, explain, troubleshoot,
and maintain without an agent's help. The owner is the person who will answer
for the code, usually the user.

Judge every edit with the **ownership test**: could the owner explain and
troubleshoot this code faster than before? Fewer lines alone does not pass.

Simplification makes existing code easier to understand while it still accepts
every input and does everything it did before. **Dead code removal** takes away
functionality that appears unnecessary, such as an unused parameter, option,
default value, fallback, branch, function, or class. It is a separate task,
even when nothing uses the code. Propose it, and remove only the items the
owner approves.

Make routine edits within scope when the user requests simplification. For a
review-only request, complete steps 1 and 3, report the candidates, and leave
the files unchanged.

## 1. Set the scope and understand the code

Use the target the user names. Otherwise use the uncommitted changes,
including relevant untracked files, and state that scope before editing. If
there are none, ask for a target. Report worthwhile candidates outside the
scope without editing them.

Inspect relevant callers, dependencies, tests, and documentation. Check Git
history when the reason for the code is unclear. Identify the behavior to
preserve: inputs and outputs, public interfaces, side effects and their order,
exceptions and edge cases, and security and performance constraints.

## 2. Establish a verification baseline

Run the applicable targeted checks before editing, using the project's
documented or configured commands. Record existing failures and mismatches
with the specification. Preserve existing behavior, including known defects,
and report the defects.

If coverage is insufficient, identify the gap and add characterization tests
when needed and within scope. Leave code unedited when its behavior cannot be
established, and say why.

When the tests do not exercise all the code you plan to edit, also compare the
old and new versions. Save a copy of the original in a new temporary folder
outside the project. Run both versions on the same inputs, including malformed
ones, and compare results, output, errors, and side effects. Use the normal
entry point and call each affected interface directly with every parameter and
option the original accepts, including ones no caller uses. Include inputs that
reach each default value and fallback. Use synthetic inputs and local stand-ins
for external systems. Write the comparison before editing, and keep its cases
when an edit makes one fail.

## 3. List the candidates

Read the scoped code from top to bottom as the owner would. Note each place
where the reader must look something up, jump between functions, or hold
several conditions in mind. Apply the user's coding standards and the
project's conventions. Read [PATTERNS.md](references/PATTERNS.md) for signals
to look for and Python examples of edits to make, ask about, or avoid.

Put each candidate in one group.

- **Simplify.** The edit passes the ownership test and preserves behavior.
- **Ask the owner.** The edit could change behavior or a public interface, or
  needs a consequential decision. This includes changing a fallback, broad
  exception handler, or validation check. Leave the code as it is, and continue
  with the other candidates.

  Get the owner's permission before renaming a function, class, constant, or
  other interface that code outside the project could use, unless evidence
  shows it is unused there. A search of this project alone is not that
  evidence. A documented list of consumers, the owner's word, or a private-name
  convention such as a leading underscore is, once a project search also finds
  no other use.
- **Dead code.** The edit would remove functionality that appears unnecessary.
  Leave it in place and record the evidence that it is unused. Evidence
  supports the proposal and does not replace the owner's approval.

  Dropping a parameter belongs here because the function accepts less. So does
  removing a public class or function, even a wrapper whose logic would remain
  elsewhere. When rewriting an expression, carry over every default and
  fallback inside it, such as `or []`, even if it looks unreachable. Inlining a
  helper with a private name is simplification because its logic remains.
- **Leave alone.** The code is already clear, or the edit only makes it
  shorter or suits a different taste.

Number the **Simplify** candidates. Each one has a single purpose, such as
flattening one function, unpacking one expression, renaming one thing, or
removing one helper. Split a candidate whose description needs "and".

Finding nothing to simplify is a valid result.

## 4. Make one simplification at a time

Checking each change alone shows which one caused a failure. For each numbered
candidate, in order:

1. Name the candidate and make only the edits it needs to leave the code
   working, such as a rename and its call sites. Save other improvements you
   notice nearby for their own candidate.
2. Run the relevant checks, including any old and new comparison, and compare
   them with the baseline.
3. Start the next candidate only after the checks match. If they do not, undo
   this candidate, confirm the baseline is restored, then rework or drop it.

Existing tests must pass without modification. If an edit would require
changing one, move it to **Ask the owner**. Investigate any unexpected
change, including a previously failing test that starts to pass.

Any difference you can name is a behavior change, including which error a
malformed input raises first. Rework the edit to remove the difference, or
undo it and move the candidate to **Ask the owner**. Also undo an edit that
fails the ownership test. Undo only that edit and preserve the user's changes.

## 5. Verify the whole result

Run the applicable configured tests, build checks, linting, formatting checks,
and type checking. Run the broader test suite when the project requires it or
the change affects shared behavior. Use formatter check mode where available
to avoid unrelated edits.

Compare the complete diff with the original. Apply the ownership test to the
result as a whole, since small edits can add up to code that is harder to
follow. Undo edits that do not help. Confirm that every interface still accepts
what it did before, apart from changes the owner approved.

After the checks pass, get one independent review of the finished change when
the user asks for it or any of these apply.

- The code is shared, runs in production, or affects security or access.
- Edited behavior remains that neither the tests nor the comparison exercised.
- The change is too large for the owner to review comfortably in one sitting.

Use a fresh `code-reviewer` where available. Give it the original, the complete
diff, the applicable standards, and the check results. Leave out your reasoning
and conclusions. Ask whether anything could behave differently or accept less,
whether an interface changed without permission, and whether the result passes
the ownership test. Check each finding yourself. Fix confirmed problems through
step 4. Follow the standing instructions if the review fails, and tell the
owner if it did not happen.

Delete the temporary files and folders you created, after confirming that each
one is yours. If deletion is blocked, give the owner the full path.

## 6. Hand the code to its owner

Write the handoff in plain English and scale it to the size of the change.

- **How it works.** Follow the main flow from input to result, naming the
  functions involved.
- **Why it is built this way.** Give the key decisions. Label a reason as
  inferred when the code, history, or documentation does not state it.
- **Where it can fail.** Say what the owner would see and where to look first.
- **What changed.** Say what each simplification made easier to follow.
- **Your decisions.** List each **Ask the owner** candidate with its location,
  the concern, and what could change. Include known defects.
- **Dead code to consider.** List each item, the evidence that it is unused,
  and what would be lost. Offer to remove approved items as a separate change.
- **Still hard to follow.** Name any remaining difficult parts and why they
  stay that way.
- **Evidence.** Report the checks run and their results, existing failures
  separately from new ones, and anything skipped, blocked, or untested. Say
  whether an independent review ran and what it found.

If no edits were made, explain why and keep the sections that still help the
owner. When following one run with real values would help, suggest that the
user invoke `code-tracing`.
