# Interactive HTML trace

Produce one version 1 JSON object for one chronological execution. The step
rules in [SKILL.md](../SKILL.md) decide what each step covers. This file covers
how to record those steps for the viewer.

For viewer changes, read [Viewer baseline](VIEWER-BASELINE.md) for layout
constraints and the visual regression fixture.

## Record the steps

Prefer one focused execution path. For a complex run, recommend shorter,
logically connected traces and name the handoff between each pair.

- **Combined call:** Use one `call` step at the call site with the caller as
  the executing frame. Name the parameter values in the explanation. The next
  step inside the function carries `parameters`, where the viewer marks them
  as new.
- **Combined return:** Use one `resume` step at the receiving line, with the
  returned frame removed from `stack`. Name the function, the value, and where
  it goes in the explanation. Add `receivedBy` when a binding receives it.
- **Combined error exit:** Use one `raise` step whose transfer goes to the
  handling frame, or ends as unhandled. Use `unwind` only for a frame that
  runs cleanup or re-raises.
- **Separate handoffs:** Use the `entry`, `return`, `resume`, and `unwind`
  kinds as individual steps when the step rules keep a handoff separate.
- **Combined checks:** Use the last check's `location` and `condition`. List
  every check with its line number and result in the explanation, because the
  viewer highlights one line.
- **Condensed call:** Use one `step` at the call site with no transfer. Show
  the resulting bindings and object states. Do not add a frame for the call.
- **Condensed loop passes:** Use `iterations` for two or more consecutive
  passes. For a single pass, use an ordinary `step` with `loops`, and give its
  values, checks, and changes in the explanation.

## Choose the view

Set `view` to the one that shows what the code mainly demonstrates. The reader
can switch to any view that has data. Follow the user's choice when they name
one.

- **`objects`:** Use for class instances whose attributes change or whose
  identity matters. Record `attributes` on every snapshot of each instance.
- **`loop`:** Use when the main point is how values develop across passes.
  Record `loopColumns` and `cells`.
- **`values`:** Use for everything else. This is the default.

Record attributes and loop columns only when they help explain the run. When
code has both, record both and open the more important one.

## Write the explanation

Keep a short, plain-text title in the trace data. The viewer shows it when the
reader points to the step's progress bar. **Current Step** shows only the
explanation, so make that text stand on its own. Start with the
operation on the highlighted line. Use short, direct sentences inspired by
ASD-STE100. Keep the Python terms, variable names, and concrete values that
explain the operation. For example, name `cursor.fetchall()` and say what it
retrieves. Put each name, expression, and value taken from the code in single
backticks, such as "`total` goes from `120` to `420`." The viewer shows that
text in the code font. It displays any other Markdown as plain characters, so
use only backticks. Explain the next transfer of control when it helps the reader. Use
Values and the condition display for details that the explanation would
otherwise repeat. Mention uncertainty in the viewer only when it affects the
path or prevents an accurate trace. Keep an example invocation in its step
explanation when it has no real source line.

## Trace format

- **Top level:** `version` is `1`. `title` names the run, including its example
  inputs when relevant. `files` maps readable file paths to objects whose
  keys are original line numbers as decimal strings and values are exact
  source lines. Include the complete relevant source and supporting excerpts.
  Keep gaps and use redacted text at the original line numbers as required.
  `frames` maps unique invocation IDs to objects with a `name`. Use a fresh
  ID for every call, including repeated calls and recursion. `steps` is the
  nonempty ordered list of event snapshots. Optional `view` is `values`,
  `objects`, or `loop`. Optional `loopColumns` maps a loop's `label` to one to
  four column names, such as `{"Port": ["port", "port < 1024", "names"]}`.
  Choose the loop variable, the deciding check, and the value being built up.
  The viewer adds the pass number.
- **Step:** Include `kind`, `title`, `explanation`, `location`, `stack`, and
  `provenance`. Use event kinds `call`, `entry`, `step`, `return`, `resume`,
  `raise`, `unwind`, `handler`, `boundary`, `result`, or `unresolved`. Use
  `step` for statements such as binding, evaluating a condition, or mutating
  a value. Keep `stack` ordered oldest caller first and executing frame last.
  A waiting caller stays on the stack while the callee runs. On a return
  step, both frames remain. On resumption, remove the returned frame.
- **Location:** Use `{"file":"main.py","line":8}` for a source event. For a
  synthetic invocation use `{"example":"add(3, 4)"}`. Add `expression` to a
  real source location when the exact call or destination expression
  matters, and add it to each `call` step so the diagram can name what the
  caller waits for. When the receiving expression repeats on the same source line,
  include its 1-based `column` (counting characters on the original line).
  Use the original statement and line, even when that line repeats.
- **Values:** Supply the active frame's current bindings in `parameters`,
  `locals`, and, when useful, `other` (qualified names for globals, nonlocals,
  or class state). An omitted group represents an empty group. Use display
  strings such as `"7"`, `"None"`, or `"'Ada'"`. Use
  `{"unknown":"reason"}` when the value is unavailable. For an object whose
  identity matters, use `{"text":"{'count': 1}","object":"counter-1"}`.
  Keep an ID stable for aliases of the same object. Record new snapshots
  after mutations and update every relevant alias where evidence supports it.
  Use optional `state` text with `object` to identify the known internal
  state. Keep it stable when the state is unchanged. Update it only for a
  supported change and use the same marker for every visible alias. Omit
  the marker when evidence is insufficient. A changed display string alone
  does not prove a state change. If it matters, explain what the operation
  changes and why, using concrete values and Python terms. For example,
  `cursor.fetchall()` consumes the remaining rows on the same cursor.
  Keep runtime evidence separate from inferences about Python semantics.
  For meaningful assignments or mutations, optionally add a `changes` list
  with objects containing `target`, `before`, and `after`; use the same value
  format for both states, with an explicit display such as `"(unbound)"`
  when needed. The viewer compares bindings with the previous snapshot of
  the same invocation. It shows parameters and relevant locals. Keep
  supporting values in `other` for verification, and use the explanation
  when an outside value explains a decision. For a list, dictionary, or
  tuple that needs multiple lines, keep the full canonical `text` value.
  Add `display` with a short `summary` and a complete `detail` string in
  Python notation. Put long collection entries on separate indented lines
  and preserve each entry's complete text. The viewer shows the detail in
  full when it is new or changed and otherwise collapses a long value to its
  summary. Use the same `text` and optional `object` to represent the same
  value and identity across snapshots.
- **Object attributes:** For a class instance, add `type` with the class name
  and `attributes`, which maps each attribute name to a value, to the `text`,
  `object`, and `state` fields. For example,
  `{"text":"Firewall(connected=True)","object":"fw-1","state":"connected=True","type":"Firewall","attributes":{"connected":"True"}}`.
  Record every attribute set so far. For an attribute that holds another
  object, give that object's own snapshot with its stable ID. After a change,
  update the snapshot under every name that refers to the object in the active
  frame. The viewer carries the change to waiting frames.
- **Loop columns:** On a step inside a loop that has `loopColumns`, add `cells`
  to that loop's entry in `loops`, with display strings only for the columns
  the step establishes. The viewer collects them into one row for each pass.
  Give each row of an `iterations` summary its complete `cells`. Leave out a
  cell when that part did not run, and the viewer shows a dash.
- **Condition and loop progress:** On a condition step, use `condition`
  with the substituted expression in `evaluated`, a JSON boolean or the
  string `"unknown"` in `result`, and optional `skipped` text for an
  operand that did not run. Use `loops` for loop progress. List the outer
  loop first. Each entry has a `label` such as `"Field"`, a positive
  `iteration`, and optional `total` when known.
- **Repeated iterations:** Use a `step` with `loops` and an `iterations`
  array to present two or more consecutive condensed passes. List each row
  in execution order with `iteration`, `item` (the loop item label),
  `value` (its relevant value in the usual value format), `outcome` (the
  checks and their results), and `location`. Keep only passes of
  the same loop in the summary. Use the last row's location and the
  scope snapshot after that iteration for the summary step. End the
  innermost loop counter at that last iteration.
- **Transfers:** `call`, `return`, `raise`, and `unwind` steps have a
  `transfer` with `to` (destination frame ID) and `location` (destination
  source or synthetic example). A return also has `value`, and its return
  location includes the exact receiving `expression` or synthetic example.
  On a call transfer, keep the ordered `arguments` list of `label` and
  `value` objects for verification. Label each argument with its call-site
  expression or keyword. Put the visible parameter assignments in the
  first step inside the callee. On caller resumption, use `receivedBy` with `group`
  (`locals` or `parameters`) and `name` when a binding receives the
  returned value. That binding must appear in the snapshot. Use
  `"receivedBy": null` when the caller discards the value. Omit the field
  when the result has no binding and needs to be shown on its own. For
  exceptions record the exception in `value` when known. Use
  `{"outcome":"unhandled","value":"ValueError('bad input')"}` for a raise or
  unwind ending in an unhandled error. For an unresolved destination use
  the `unresolved` step and explain the possible destinations and what
  evidence would resolve them. Keep opaque calls at their boundary and
  explain their effects, result, or exception without adding an invented
  frame.
- **Evidence:** Use `"provenance":"inferred"` for steps reasoned from source.
  Use `"provenance":"observed"` only with supporting runtime evidence, and
  include a short, redacted `evidence` reference in the step. An inferred
  step can also cite evidence without claiming it was directly observed.
  A run can contain both kinds. Record assumptions or unknown branches in
  the affected explanation. An assumed continuation belongs to a labeled
  example. Keep provenance in the trace data for verification.

## Minimal example

This synthetic example shows a combined call, a return that computes a value,
and the final result at the caller.

```json
{
  "version": 1,
  "title": "double(7) example",
  "files": {"example.py": {"4": "def double(value):", "5": "    return value * 2"}},
  "frames": {"caller": {"name": "Example caller"}, "call-1": {"name": "double"}},
  "steps": [
    {
      "kind": "call",
      "title": "Call double",
      "explanation": "Call `double` with `value = 7`.",
      "location": {"example": "double(7)"},
      "stack": ["caller"],
      "transfer": {
        "to": "call-1",
        "location": {"file": "example.py", "line": 4},
        "arguments": [{"label": "7", "value": "7"}]
      },
      "provenance": "inferred"
    },
    {
      "kind": "return",
      "title": "Return 14",
      "explanation": "`7 * 2` is `14`. Return `14` to the waiting call.",
      "location": {"file": "example.py", "line": 5},
      "stack": ["caller", "call-1"],
      "parameters": {"value": "7"},
      "transfer": {"to": "caller", "location": {"example": "double(7)"}, "value": "14"},
      "provenance": "inferred"
    },
    {
      "kind": "resume",
      "title": "Finish the call",
      "explanation": "The example call `double(7)` evaluates to `14`.",
      "location": {"example": "double(7)"},
      "stack": ["caller"],
      "provenance": "inferred"
    }
  ]
}
```

## Create and check the artifact

1. Verify source references, chronological order, scope snapshots, transfers,
   and provenance against the source and any supplied runtime evidence.
   Redact confidential material before writing the trace JSON. Use a private
   local staging location and a new local output path.
2. Run `python3 -B ~/.agents/skills/code-tracing/scripts/render_trace.py TRACE.json NEW.html`.
   This validates and renders data without importing or executing the target.
   If validation fails, correct the data against the trace evidence and
   retry. Keep project source read-only.
3. Confirm the new HTML opens offline. Check the starting event, a meaningful
   transfer or value change, and the final result or error against the trace.
   Exercise navigation when a local browser is available. Report any check
   you could not perform. Link to the HTML in chat and state the run's
   provenance, assumptions, or unresolved outcome. Keep source and trace
   data local and remove the intermediate JSON once it is no longer needed.
