"""Recorded snapshots for the canonical viewer's visual regression."""

from trace_cases import event, trace


def canonical():
    path = "example.py"
    source = {1: "def collect():"}
    source.update({2: "    batch = []", 3: "    alias = batch", 4: "    count = 0",
                   5: "    batch.append('vpn-01')", 6: "    count = 1", 7: "    batch = ['vpn-01']"})
    source.update({line: "    pass" for line in range(8, 98)})
    source[97] = "    collection = list(range(80))"
    source[98] = "    note = " + repr("endpoint-" * 120)
    source[99] = "    state = external_status(batch)"
    empty = {"text": "[]", "object": "list-1", "state": "empty"}
    grown = {"text": "['vpn-01']", "object": "list-1", "state": "one item"}
    replacement = {"text": "['vpn-01']", "object": "list-2", "state": "one item"}
    unsupported = {"text": "['vpn-01', ...]", "object": "list-2"}
    steps = [
        event("entry", "Enter collect", 1, "f", file=path),
        event("step", "Introduce the list", 2, "f", file=path, locals={"batch": empty}),
        event("step", "Share the list", 3, "f", file=path, locals={"batch": empty, "alias": empty}),
        event("step", "Introduce the count", 4, "f", file=path,
              locals={"batch": empty, "alias": empty, "count": "0"}),
        event("step", "Append to the shared list", 5, "f", file=path,
              explanation="batch.append() adds 'vpn-01' to the list shared by batch and alias.",
              locals={"batch": grown, "alias": grown, "count": "0"}),
        event("step", "Assign a new count", 6, "f", file=path,
              locals={"batch": grown, "alias": grown, "count": "1"}),
        event("step", "Assign a different list", 7, "f", file=path,
              locals={"batch": replacement, "alias": grown, "count": "1"}),
    ]
    bindings = steps[-1]["locals"]
    steps.extend(event("step", "Continue", line, "f", file=path, locals=bindings)
                 for line in range(8, 97))
    collection = list(range(80))
    bindings = {**bindings, "collection": {
        "text": repr(collection), "object": "collection",
        "display": {"summary": "80 integers",
                    "detail": "[\n" + "\n".join(f"    {item}," for item in collection) + "\n]"},
    }}
    steps.append(event("step", "Build the collection", 97, "f", file=path, locals=bindings))
    bindings = {**bindings, "note": repr("endpoint-" * 120)}
    steps.extend([
        event("step", "Store the note", 98, "f", file=path, locals=bindings),
        event("boundary", "Check the external status", 99, "f", file=path,
              explanation="The external result is unknown. The trace cannot establish how it affects the list.",
              locals={**bindings, "batch": unsupported, "state": {"unknown": "No response supplied"}}),
    ])
    return trace("Canonical viewer regression", {path: source}, {"f": "collect"}, steps)
