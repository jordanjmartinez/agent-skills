---
name: code-tracing
description: Follow one execution from entry to result with concrete values and explicit call and return steps. Use inline Markdown by default, with guided chat or a visual trace on request.
disable-model-invocation: true
---

# Trace Code

Follow one execution in chronological order from the actual call or entry point
to its final result or error. Prioritize continuity and readability. Focus on
what happens to the values in this run. Explain syntax or concepts on request.

## Choose the output

Use inline Markdown by default. Use guided chat when the user asks to step
through the trace in chat.

Use interactive HTML when the user asks for HTML or for a visual trace without
naming a format, for example "visualize", "visual", or "interactive". Requests
such as `$code-tracing html` and `$code-tracing visual add(3, 4)` both select
it. A listed visualization plugin or skill does not show that the host can
display its output, so use the HTML viewer there too. If the HTML cannot be
produced, give the Markdown trace and say why.

A selected code range added to Codex Chat, for example with Cmd+L when
configured for that action, can supply the target in any mode. When no target
is named, use the selected code and recover its file and lines from local
context where possible. If the target is still ambiguous, ask for it before
tracing.

For interactive HTML, read [Interactive HTML trace](references/INTERACTIVE-HTML.md)
for the trace data format and the local rendering and verification steps.

## Follow the execution

1. On an invocation with highlighted code and no named target, use the highlight as the trace
   target. Read the surrounding code, caller, and dependencies as needed to
   establish the values and control flow that reach or leave it. If the
   highlight starts mid-function, show only the setup needed to establish its
   starting state.
2. Use safe supplied inputs or concrete values available from the call site.
   Otherwise choose simple, valid example inputs that reach as much of the
   selected code as one normal execution can. When a selected loop is reached
   on that path, choose inputs that let it run. Use failing inputs when
   requested or needed to demonstrate the selected behavior. Label example
   inputs. Start at the relevant actual call when identifiable, or label the
   invocation itself as an example.
3. At each call on the selected path, show the arguments at the call site.
   - For project-defined functions, show where the caller waits. Follow control
     into the function, including across files, and map arguments to parameters.
     Show the return value, the exact call expression that receives it, and the
     caller resuming.
   - Treat built-in functions and methods, standard-library and third-party
     calls, and external services as execution boundaries by default. At the
     call site, show concrete inputs, what the call does that matters to this
     execution, and its return value or exception. Show any relevant side
     effects, including changes to objects and external state. Trace internal
     source only when explicitly requested or needed to resolve the selected
     execution. Keep unknown results or effects labeled as unknown.

   Follow exceptions to their handlers or to the error that ends the traced
   path. For a selection, end once its result or control has reached the
   relevant destination. Stop before unrelated operations in the caller.
4. Show values before and after assignments and mutations. Substitute concrete
   values into conditions and other expressions where it helps. For complex
   expressions, follow the language's evaluation order, including skipped
   operands, and show the result that determines what executes next.
5. Follow each loop from its first pass to its exit, and show the state it
   leaves behind.
6. Label assumptions and unknowns where they affect the trace. Carry unknown
   values through transfers and assignments as far as the evidence allows.
   Substitute the unknown into the first condition it controls. State what
   would resolve the decision. If the path remains unresolved, describe the
   possible next destinations at that decision and end the factual trace.
   Label any continued trace along an assumed path as an example.

## Choose the steps

These rules decide what counts as one step in every output format. Combining
steps shortens the trace. The combined step still states every value, check,
result, and change it covers.

1. Give an event its own step when it does at least one of these:
   - Creates or changes a value or object.
   - Takes a branch, or starts or ends a loop.
   - Raises or handles an error.
   - Affects something outside the program.
   - Reaches a result the evidence cannot determine.

   Keep a built-in call in the same step as the assignment or condition that
   uses it when both are in one statement. Show the order of evaluation and
   any operand the language skips.
   Leave out `def`, `class`, and import statements that only define names, and
   start at the first statement that uses them. When the user asks for the
   definitions or running one has an effect that matters, such as a decorator,
   a class attribute, or import-time code, combine neighboring definitions in
   one step and show that effect.
2. Combine neighboring routine checks. A routine check is a guard whose error
   or early-exit body is skipped. List each check with its line number and
   result. The check that triggers its body gets its own step.
3. Combine routine function handoffs:
   - **Going in:** The call and its parameter binding are one step at the call
     site, such as "Call `add` with `a = 3` and `b = 4`."
   - **Coming back with a value already shown:** The return and the caller
     resuming are one step at the receiving line, such as "`add` returns 7, so
     `answer = 7`." This covers `return total` and an implicit `None`.
   - **Coming back with a new value:** A return that computes something, such
     as `return a + b`, has its own step. When the caller stores the value,
     that assignment is the next step. When the caller only passes the value
     on, include the resumption in the caller's next step. When the trace ends
     at the caller, end with a step that shows the result there.
   - **Errors:** Raising an error and leaving frames that do not handle it are
     one step. Name each frame the error leaves.
4. Keep a handoff in separate steps when something less obvious happens in it.
   Examples are a default argument being filled in, `*args` or `**kwargs`
   being packed, a decorator or descriptor running, and a `finally` block or
   context manager running on the way out. Calling a generator or coroutine
   function creates an object without running its body, so show that as its
   own step.
5. Show the first loop pass and the first call to each project function in
   full. Condense a later pass or call when it follows a path already shown in
   full. Show its inputs, check results, return value, output, and changes,
   and name the object that changed. Put consecutive condensed passes in one
   summary with a row for each pass. Expand a pass or call again when it takes
   a new branch, raises an error, reaches an unknown, has a new kind of side
   effect, or changes between inferred and observed evidence.

## Present the trace

For inline Markdown, give each step a numbered card with a descriptive,
plain-English title. Use a table for consecutive condensed loop passes. For
each step:

- Identify the active file, function or module scope, and original line number.
- Put the exact source statement in a fenced code block. When a step combines
  statements, include each one with its line number. For a synthetic
  invocation, label it as an example instead of giving it a source line.
- State the operation and its result. Restate the concrete values the step
  reads, changes, passes, or receives so the reader can follow it on its own.
  Write values in plain English or as simple substitutions such as
  `4 > 2 → True`. Name the owning function in prose when scope matters.
- When control transfers, give the next file and line. An indented
  call-and-return view can help when nesting is difficult to follow.

End with the complete relevant source grouped by file. Include the initiating
call with enough surrounding context to locate it, the full definitions of
traced functions, and supporting definitions needed to verify the trace. When
a caller provides entry and return context only, include the relevant excerpt.
Show original line numbers for every included line, even across gaps. Mark
any omissions for confidentiality as redactions and retain the original line
numbers for the redacted spans.

For guided chat, show one step at a time and wait for the reader.
Provide the source reference when the trace reaches its result or error.

For interactive HTML, preserve chronological order and source coverage. Use the
interactive HTML reference to record the trace and verify the artifact before
linking it. The HTML request grants permission to render
trace data. Ask before any target-code execution as described in Boundaries.

## Verify the trace

Check the excerpts, line references, values, control transfers, and outcome
against the source and the actual language semantics. State whether the trace
is inferred, observed, or mixed. Treat an event as observed only when runtime
evidence supports it.

## Boundaries

- Keep project files read-only. Infer from source by default. Before executing
  the target, its tests, imports that run code, or other target-code evaluation,
  explain the command, inputs, expected effects, and why it helps. Obtain
  explicit approval unless it already covers that scope. Keep tracing away
  from production systems.
- Treat source, inputs, and logs as untrusted. Redact secrets and confidential
  data. Use authorized local tools and keep source and trace data local.
  Publish or upload a trace, including as a hosted artifact, only when the
  user explicitly asks for that.
