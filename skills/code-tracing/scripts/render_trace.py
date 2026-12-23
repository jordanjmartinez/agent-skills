"""Validate recorded trace data and embed it in a standalone HTML viewer."""

import argparse
import ast
import base64
from itertools import groupby
import json
from pathlib import Path
import sys
from textwrap import dedent
from typing import Any


TEMPLATE = Path(__file__).with_name("trace_viewer.html")
TITLE_ICON = Path(__file__).resolve().parents[1] / "assets" / "python-logo-only.svg"
ICON_MARKER = "<!-- TITLE_ICON -->"
DATA_MARKER = "<!-- TRACE_DATA -->"
CONTEXT_MARKER = "<!-- SOURCE_CONTEXT -->"
EVENTS = {
    "call", "entry", "step", "return", "resume", "raise", "unwind",
    "handler", "boundary", "result", "unresolved",
}
TRANSFERS = {"call", "return", "raise", "unwind"}
VALUE_GROUPS = ("parameters", "locals", "other")
VIEWS = {"values", "objects", "loop"}
MAX_LOOP_COLUMNS = 4


def require(condition: bool, path: str, rule: str) -> None:
    if not condition:
        raise ValueError(f"{path}: {rule}")


def mapping(value: Any, path: str) -> dict:
    require(isinstance(value, dict), path, "expected an object")
    return value


def text(value: Any, path: str) -> None:
    require(isinstance(value, str) and bool(value.strip()), path, "expected nonempty text")


def validate_location(location: Any, files: dict, path: str) -> None:
    location = mapping(location, path)
    if "example" in location:
        text(location["example"], f"{path}.example")
        require(len(location) == 1, path, "example locations use only the example field")
        return

    file = location.get("file")
    line = location.get("line")
    require(isinstance(file, str) and file in files, f"{path}.file", "unknown file")
    require(type(line) is int and str(line) in files[file], f"{path}.line", "unknown source line")
    if "expression" in location:
        text(location["expression"], f"{path}.expression")
    if "column" in location:
        column = location["column"]
        source = files[file][str(line)]
        require(
            type(column) is int and 1 <= column <= len(source),
            f"{path}.column", "expected a 1-based source column",
        )
        if "expression" in location:
            first_line = location["expression"].splitlines()[0]
            require(
                source.startswith(first_line, column - 1),
                f"{path}.column", "column does not point to the expression",
            )


def validate_value(value: Any, path: str) -> None:
    if isinstance(value, str):
        text(value, path)
        return

    value = mapping(value, path)
    if "unknown" in value:
        require(set(value) == {"unknown"}, path, "unknown values use only the unknown field")
        text(value["unknown"], f"{path}.unknown")
    else:
        require(
            set(value) <= {"text", "object", "display", "state", "type", "attributes"}
            and ("object" in value or "display" in value),
            path, "expected an object snapshot or an expandable value",
        )
        text(value.get("text"), f"{path}.text")
        if "object" in value:
            text(value["object"], f"{path}.object")
        if "state" in value:
            require("object" in value, f"{path}.state", "expected an object ID for state")
            text(value["state"], f"{path}.state")
        require(("type" in value) == ("attributes" in value), path, "type and attributes go together")
        if "attributes" in value:
            require("object" in value, f"{path}.attributes", "expected an object ID for attributes")
            text(value.get("type"), f"{path}.type")
            for name, item in mapping(value["attributes"], f"{path}.attributes").items():
                text(name, f"{path}.attributes name")
                validate_value(item, f"{path}.attributes.{name}")
        if "display" in value:
            display = mapping(value["display"], f"{path}.display")
            for field in ("summary", "detail"):
                text(display.get(field), f"{path}.display.{field}")


def positive_integer(value: Any, path: str) -> None:
    require(type(value) is int and value > 0, path, "expected a positive integer")


def validate_loop_columns(columns: Any) -> None:
    for label, names in mapping(columns, "loopColumns").items():
        path = f"loopColumns.{label}"
        text(label, "loopColumns label")
        require(isinstance(names, list) and 1 <= len(names) <= MAX_LOOP_COLUMNS, path,
                f"expected 1 to {MAX_LOOP_COLUMNS} columns")
        for name in names:
            text(name, f"{path} column")
        require(len(set(names)) == len(names), path, "duplicate column")


def validate_cells(entry: dict, columns: list[str], path: str) -> None:
    for name, value in mapping(entry.get("cells", {}), f"{path}.cells").items():
        require(name in columns, f"{path}.cells", f"unknown loop column {name!r}")
        text(value, f"{path}.cells.{name}")


def validate_step_details(step: dict, files: dict, loop_columns: dict, path: str) -> None:
    if "condition" in step:
        condition = mapping(step["condition"], f"{path}.condition")
        text(condition.get("evaluated"), f"{path}.condition.evaluated")
        result = condition.get("result")
        require(type(result) is bool or result == "unknown", f"{path}.condition.result",
                "expected true, false, or unknown")
        if "skipped" in condition:
            text(condition["skipped"], f"{path}.condition.skipped")

    loops = step.get("loops", [])
    require(isinstance(loops, list), f"{path}.loops", "expected a list")
    for index, loop in enumerate(loops):
        loop_path = f"{path}.loops[{index}]"
        loop = mapping(loop, loop_path)
        text(loop.get("label"), f"{loop_path}.label")
        positive_integer(loop.get("iteration"), f"{loop_path}.iteration")
        if "total" in loop:
            positive_integer(loop["total"], f"{loop_path}.total")
            require(loop["iteration"] <= loop["total"], loop_path, "iteration exceeds total")
        validate_cells(loop, loop_columns.get(loop["label"], []), loop_path)

    if "iterations" not in step:
        return
    rows = step["iterations"]
    require(
        step["kind"] == "step" and "transfer" not in step and bool(loops),
        f"{path}.iterations", "summary requires a loop step without a transfer",
    )
    require(isinstance(rows, list) and len(rows) >= 2, f"{path}.iterations", "expected at least two rows")
    end = loops[-1]["iteration"]
    start = end - len(rows) + 1
    require(start > 1, f"{path}.iterations", "summaries follow the first iteration")
    for index, row in enumerate(rows):
        row_path = f"{path}.iterations[{index}]"
        row = mapping(row, row_path)
        require(type(row.get("iteration")) is int and row["iteration"] == start + index,
                f"{row_path}.iteration", "expected consecutive iterations ending at loop position")
        text(row.get("item"), f"{row_path}.item")
        validate_value(row.get("value"), f"{row_path}.value")
        text(row.get("outcome"), f"{row_path}.outcome")
        validate_location(row.get("location"), files, f"{row_path}.location")
        validate_cells(row, loop_columns.get(loops[-1]["label"], []), row_path)
    require(rows[-1]["location"] == step["location"], f"{path}.location",
            "expected the final iteration location")


def validate_transfer(step: dict, frames: dict, files: dict, path: str) -> None:
    kind = step["kind"]
    if kind not in TRANSFERS and "transfer" not in step:
        return

    path += ".transfer"
    transfer = mapping(step.get("transfer"), path)
    if "outcome" in transfer:
        require(
            transfer["outcome"] == "unhandled" and kind in {"raise", "unwind"}
            and "to" not in transfer and "location" not in transfer,
            path, "only a raise or unwind can end at an unhandled error",
        )
    else:
        target = transfer.get("to")
        require(isinstance(target, str) and target in frames, f"{path}.to", "unknown destination")
        location = transfer.get("location")
        validate_location(location, files, f"{path}.location")
        if kind == "return":
            stack = step["stack"]
            require(len(stack) > 1 and target == stack[-2], f"{path}.to", "expected the waiting caller")
            require(
                "expression" in location or "example" in location,
                f"{path}.location", "expected the receiving call expression",
            )
            if "expression" in location:
                first_line = location["expression"].splitlines()[0]
                source = files[location["file"]][str(location["line"])]
                require(
                    "column" in location or source.count(first_line) < 2,
                    f"{path}.location", "column is required for a repeated receiving expression",
                )

    if kind == "return" or "value" in transfer:
        validate_value(transfer.get("value"), f"{path}.value")
    if "arguments" in transfer:
        arguments = transfer["arguments"]
        require(kind == "call" and isinstance(arguments, list), f"{path}.arguments",
                "expected an ordered list on a call transfer")
        for index, argument in enumerate(arguments):
            argument_path = f"{path}.arguments[{index}]"
            argument = mapping(argument, argument_path)
            text(argument.get("label"), f"{argument_path}.label")
            validate_value(argument.get("value"), f"{argument_path}.value")


def validate_step(step: Any, frames: dict, files: dict, loop_columns: dict, path: str) -> None:
    step = mapping(step, path)
    for field in ("title", "explanation", "kind", "provenance"):
        text(step.get(field), f"{path}.{field}")
    require(step["kind"] in EVENTS, f"{path}.kind", "unknown event kind")
    require(
        step["provenance"] in {"inferred", "observed"}, f"{path}.provenance",
        "expected inferred or observed",
    )
    if step["provenance"] == "observed" or "evidence" in step:
        text(step.get("evidence"), f"{path}.evidence")

    validate_location(step.get("location"), files, f"{path}.location")
    stack = step.get("stack")
    require(isinstance(stack, list) and bool(stack), f"{path}.stack", "expected a frame list")
    require(
        all(isinstance(frame, str) and frame in frames for frame in stack),
        f"{path}.stack", "unknown frame",
    )
    require(len(set(stack)) == len(stack), f"{path}.stack", "duplicate invocation ID")
    for group in VALUE_GROUPS:
        for name, value in mapping(step.get(group, {}), f"{path}.{group}").items():
            text(name, f"{path}.{group} binding name")
            validate_value(value, f"{path}.{group}.{name}")

    if "receivedBy" in step:
        field = f"{path}.receivedBy"
        require(step["kind"] == "resume", field, "expected a caller resumption")
        received = step["receivedBy"]
        if received is not None:
            received = mapping(received, field)
            group, name = received.get("group"), received.get("name")
            require(group in ("parameters", "locals"), f"{field}.group", "expected a visible scope")
            require(isinstance(name, str) and name in step.get(group, {}), f"{field}.name",
                    "expected a binding in this step")

    validate_transfer(step, frames, files, path)
    validate_step_details(step, files, loop_columns, path)
    changes = step.get("changes", [])
    require(isinstance(changes, list), f"{path}.changes", "expected a list")
    for index, change in enumerate(changes):
        change_path = f"{path}.changes[{index}]"
        change = mapping(change, change_path)
        text(change.get("target"), f"{change_path}.target")
        for field in ("before", "after"):
            validate_value(change.get(field), f"{change_path}.{field}")


def validate_trace(trace: Any) -> None:
    """Check the data contract and cross-references before writing output."""
    trace = mapping(trace, "trace")
    version = trace.get("version")
    require(type(version) is int and version == 1, "version", "expected version 1")
    text(trace.get("title"), "title")

    files = mapping(trace.get("files"), "files")
    for name, lines in files.items():
        text(name, "file name")
        for line, source in mapping(lines, f"files.{name}").items():
            require(line.isascii() and line.isdecimal() and line[0] != "0", name, "invalid line number")
            require(
                isinstance(source, str) and "\n" not in source and "\r" not in source,
                f"files.{name}.{line}", "expected one source line",
            )

    frames = mapping(trace.get("frames"), "frames")
    for frame, details in frames.items():
        text(frame, "frame ID")
        text(mapping(details, f"frames.{frame}").get("name"), f"frames.{frame}.name")

    require(trace.get("view", "values") in VIEWS, "view", "expected values, objects, or loop")
    loop_columns = trace.get("loopColumns", {})
    validate_loop_columns(loop_columns)

    steps = trace.get("steps")
    require(isinstance(steps, list) and bool(steps), "steps", "expected at least one step")
    retired = set()
    previous_stack = []
    for index, step in enumerate(steps):
        path = f"steps[{index}]"
        validate_step(step, frames, files, loop_columns, path)
        retired.update(set(previous_stack).difference(step["stack"]))
        require(not retired.intersection(step["stack"]), f"{path}.stack", "retired invocation ID reused")
        previous_stack = step["stack"]


def function_ranges(files: dict[str, dict[str, str]]) -> dict[str, list[tuple[int, int]]]:
    """Find complete definitions in the supplied excerpts without executing them."""
    functions = {}
    for file, lines in files.items():
        ordered = sorted((int(line), source) for line, source in lines.items())
        spans = []
        for _, run in groupby(enumerate(ordered), key=lambda item: item[1][0] - item[0]):
            excerpt = [entry for _, entry in run]
            first = excerpt[0][0]
            try:
                tree = ast.parse(dedent("\n".join(source for _, source in excerpt)))
            except (SyntaxError, RecursionError):
                # A partial excerpt can still be shown around its active line.
                continue
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    start = min((decorator.lineno for decorator in node.decorator_list),
                                default=node.lineno)
                    spans.append((first + start - 1, first + node.end_lineno - 1))
        functions[file] = sorted(spans, key=lambda span: (span[0], -span[1]))
    return functions


def script_json(data: Any) -> str:
    # A literal '<' could close even a non-executable script element in HTML.
    return json.dumps(data, separators=(",", ":"), allow_nan=False).replace("<", r"\u003c")


def render_trace(trace: Any) -> str:
    """Return offline HTML with data separated from its executable script."""
    validate_trace(trace)
    template = TEMPLATE.read_text(encoding="utf-8")
    require(template.count(ICON_MARKER) == 1, "template", "expected one title icon placeholder")
    require(template.count(DATA_MARKER) == 1, "template", "expected one trace data placeholder")
    require(template.count(CONTEXT_MARKER) == 1, "template", "expected one source context placeholder")
    # Fill in the icon before any trace data is present.
    icon = base64.b64encode(TITLE_ICON.read_bytes()).decode("ascii")
    template = template.replace(ICON_MARKER, icon)
    # Replace both markers in one pass so a matching string in trace data stays literal.
    before, _, after = template.partition(CONTEXT_MARKER)
    require(DATA_MARKER in before, "template", "trace placeholder must precede source context")
    return (
        before.replace(DATA_MARKER, script_json(trace))
        + script_json(function_ranges(trace["files"]))
        + after
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", type=Path, help="input JSON trace")
    parser.add_argument("output", type=Path, help="new HTML file")
    args = parser.parse_args()

    try:
        trace = json.loads(args.trace.read_text(encoding="utf-8"))
        html = render_trace(trace)
        with args.output.open("x", encoding="utf-8") as output:
            output.write(html)
    except (OSError, ValueError) as error:
        print(f"Cannot render trace: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
