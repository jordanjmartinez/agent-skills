# Interactive viewer baseline v3.0

Read this before changing the HTML viewer. The installed
[scripts/trace_viewer.html](../scripts/trace_viewer.html) is the implementation
source of truth. The [canonical fixture](../tests/baseline_case.py) and the
[view fixtures](../tests/view_cases.py) provide deterministic source, object
states, and navigation for visual regression.

## Page layout

Keep the fixed title "Python Code Trace" at the top, with the 22 px Python logo
directly before it. The logo lines up with the left edge of the page and does
not make the title row taller. Its file in `assets/` is the unedited official
logo, so keep its colors and shape as they are. The renderer embeds it in each
report. The step position and progress bars share one row with the controls on
the right.

Design first for a laptop or desktop window. The page is up to 1600 px wide
with two columns split 55/45. Source Code is on the left above Execution
Diagram. Current Step is on the right above the Values, Objects, and Loop
panel. At 1100 px and below, the panels stack as Source Code, Current Step,
Values, then Execution Diagram. Only viewport width controls this reflow.
Trace length, files, and execution shape use the same template.

Use the bounded source viewport and keep the active line visible. A long code
line wraps under its own line number, indented past its start, so code never
scrolls sideways. Long values scroll in place horizontally and keep their
recorded formatting.

Each panel reserves the height of its tallest step, up to its limit, so
panels stay in place during navigation. Taller content scrolls in its panel.

## Emphasis and color

Guide the eye from the highlighted line, to the explanation, to what changed,
and then to the diagram. Panel titles are small and muted. Code and the
explanation are the largest text. Unchanged values and waiting functions are
muted.

The palette is dim navy and sage, chosen for low glare. Keep text at a contrast
of at least 4.5 to 1. Each status color has one meaning:

- **Green:** active. It marks the current line, the running function, the
  current step and passes, `self`, and the function that handles an error.
- **Amber:** a changed value or object.
- **Blue:** a new value or object.
- **Rose:** an error. It marks the raising line, its function, and the path the
  error takes.

Words, arrows, or labels accompany these colors. Operators such as `>=` appear
as typed, without joined symbols.

## Navigation

The slim progress bars show the position. Clicking a bar jumps to its step, and
pointing to it shows the step title. They are a mouse shortcut, hidden from
assistive technology. The buttons and the left and right arrow keys are the
main controls. Next is green, Previous is muted, and Restart has no border.

A changed value briefly shows an amber background. This is off when the system
reduces motion.

## Panel behavior

- **Current Step:** Text in backticks uses the code font. Traces without
  backticks still render.
- **Execution Diagram:** The running function uses the same bar and background
  as the highlighted line and names that line. Each waiting function shows
  where it is paused and its values in muted text. Paths longer than five
  functions show the first caller and the latest three, with a button for the
  rest. An error shows an upward path through every function it leaves, to the
  one that handles it.
- **View switch:** The trace opens in its recorded view. A thin underline marks
  the selected view. The switch lists only views with data, and is hidden when
  Values is the only one. The reader's choice persists between steps.
- **Values:** A change shows the old and new value. "New" marks a name that
  appears for the first time. A parameter that receives an object already in
  the trace is not new. A value longer than six lines opens in full when new
  or changed, and otherwise collapses to its summary. The full value is always
  one click away.
- **Objects:** One card represents one object and shows every name for it as a
  tag, with a green tag for `self`. Each attribute uses one row. At most three
  cards appear, favoring changed objects and then objects used in the step. A
  note names the rest. A card shows six attributes, changed ones first, with a
  button for the rest. An attribute that holds another named object shows that
  name. A list, dictionary, or tuple gets a card only when two names share it.
- **Loop:** One table grows from the first pass and scrolls to the current
  pass. Earlier passes are muted. A nested loop shows the inner passes of the
  current outer pass. A dash means that part did not run in that pass, and a
  note under the table says so. A finished table stays in view after its
  function returns, until a running function has its own loop ahead.

Trace data without object attributes or loop columns must still render.

Obtain explicit user approval for visual redesigns. Accessibility and
rendering bug fixes may preserve this baseline while correcting behavior.
