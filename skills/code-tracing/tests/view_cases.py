"""Hand-checked fixtures for object cards, loop columns, and deep call paths."""

from trace_cases import event, site, trace, transfer


def instance(identity, kind, **attributes):
    """Describe an object snapshot whose attributes appear on a card."""
    shown = ", ".join(f"{name}={value if isinstance(value, str) else value['type']}"
                      for name, value in attributes.items())
    return {"text": f"{kind}({shown})", "object": identity, "state": shown,
            "type": kind, "attributes": attributes}


def object_view():
    """fw1 changes inside connect while fw2 stays visible and unchanged."""
    first_off = instance("fw-1", "Firewall", hostname="'FW-01'", connected="False")
    first_on = instance("fw-1", "Firewall", hostname="'FW-01'", connected="True")
    second_off = instance("fw-2", "Firewall", hostname="'FW-02'", connected="False")
    second_on = instance("fw-2", "Firewall", hostname="'FW-02'", connected="True")
    call = event("call", "Call connect. self is the same object as fw1.", 6, "m",
                 locals={"fw1": first_off, "fw2": second_off}, transfer=transfer("c", site("main.py", 2)))
    call["location"]["expression"] = "fw1.connect()"
    return {**trace("Object view", {"main.py": {
        1: "class Firewall:", 2: "    def connect(self):", 3: "        self.connected = True",
        6: "fw1.connect()", 7: "fw2.connect()",
    }}, {"m": "<module>", "c": "Firewall.connect"}, [
        call,
        event("step", "Set `connected` to `True` on `fw1`.", 3, "m c", parameters={"self": first_on},
              changes=[{"target": "self.connected", "before": "False", "after": "True"}]),
        event("resume", "connect returns None, which is not used.", 6, "m",
              locals={"fw1": first_on, "fw2": second_off}, receivedBy=None),
        event("step", "connect runs again and changes fw2.", 7, "m",
              locals={"fw1": first_on, "fw2": second_on}),
    ]), "view": "objects"}


def object_limits():
    """Four objects, a link between two, a shared list, and nine attributes on one card."""
    attributes = {"name": "'core'", "site": "'DC1'", "role": "'hub'", "vlan": "10", "asn": "65001",
                  "mtu": "9000", "serial": "'X1'", "owner": "'net'"}
    core_down = instance("d-1", "Device", **attributes, up="False")
    core_up = instance("d-1", "Device", **attributes, up="True")
    lab = instance("d-3", "Device", name="'lab'")
    spare = instance("d-4", "Device", name="'spare'")

    def bindings(core, tags):
        shared = {"text": tags, "object": "list-1", "state": tags}
        return {"core": core, "edge": instance("d-2", "Device", name="'edge'", peer=core),
                "lab": lab, "spare": spare, "tags": shared, "alias": shared}

    return {**trace("Object limits", {"main.py": {
        1: "devices = load_devices(site='DC1', role='hub', include_spares=True, include_lab_equipment=True, "
           "timeout_seconds=30)", 2: "core.up = True", 3: "alias.append('prod')",
    }}, {"m": "<module>"}, [
        event("step", "The devices exist.", 1, "m", locals=bindings(core_down, "['lan']")),
        event("step", "Set up to True on core.", 2, "m", locals=bindings(core_up, "['lan']")),
        event("step", "Append through alias. tags shows the change.", 3, "m",
              locals=bindings(core_up, "['lan', 'prod']")),
    ]), "view": "objects"}


def loop_view():
    """Twelve passes fill one table that starts with the first pass."""
    count = 12

    def step(text, line, total, n, iteration, cells, **state):
        loops = [{"label": "Pass", "iteration": iteration, "total": count, "cells": cells}]
        return event("step", text, line, "m", locals={"total": str(total), "n": str(n)}, loops=loops, **state)

    totals = {n: sum(range(1, n + 1)) for n in range(1, count + 1)}
    rows = [{"iteration": n, "item": str(n), "value": str(totals[n]), "outcome": "Added.",
             "location": site("main.py", 3), "cells": {"n": str(n), "total": str(totals[n])}}
            for n in range(3, count + 1)]
    summary = step("Passes 3 to 12 repeat the same path.", 3, totals[count], count, count, {}, iterations=rows)
    return {**trace("Loop view", {"main.py": {
        1: "total = 0", 2: "for n in range(1, 13):", 3: "    total += n", 4: "print(total)",
    }}, {"m": "<module>"}, [
        event("step", "total = 0.", 1, "m", locals={"total": "0"}),
        step("Start pass 1.", 2, 0, 1, 1, {"n": "1"}),
        step("Add 1.", 3, 1, 1, 1, {"total": "1"}),
        step("Pass 2 adds 2.", 3, 3, 2, 2, {"n": "2", "total": "3"}),
        summary,
        event("step", "The loop ends. Print 78.", 4, "m", locals={"total": "78", "n": "12"}),
    ]), "view": "loop", "loopColumns": {"Pass": ["n", "total"]}}


def finished_loop():
    """A loop's function returns, and a second call to it starts a loop of its own."""
    def in_loop(text, stack, limit, n, total):
        cells = {"n": str(n), "total": str(total)}
        return event("step", text, 4, stack, parameters={"limit": str(limit)}, locals=cells,
                     loops=[{"label": "Pass", "iteration": n, "total": limit, "cells": cells}])

    return {**trace("Finished loop", {"main.py": {
        1: "def add_up(limit):", 2: "    total = 0", 3: "    for n in range(1, limit + 1):",
        4: "        total += n", 5: "    return total",
        7: "first = add_up(2)", 8: "second = add_up(3)",
    }}, {"m": "<module>", "a": "add_up", "b": "add_up"}, [
        event("call", "Call add_up with limit = 2.", 7, "m", transfer=transfer("a", site("main.py", 1))),
        event("step", "total = 0.", 2, "m a", parameters={"limit": "2"}, locals={"total": "0"}),
        in_loop("Add 1.", "m a", 2, 1, 1),
        in_loop("Add 2.", "m a", 2, 2, 3),
        event("resume", "add_up returns 3, so first = 3.", 7, "m", locals={"first": "3"}),
        event("call", "Call add_up with limit = 3.", 8, "m", locals={"first": "3"},
              transfer=transfer("b", site("main.py", 1))),
        event("step", "total = 0.", 2, "m b", parameters={"limit": "3"}, locals={"total": "0"}),
        in_loop("Add 1.", "m b", 3, 1, 1),
    ]), "view": "loop", "loopColumns": {"Pass": ["n", "total"]}}


def recursion():
    """Eight nested calls exceed the call path's default length."""
    depth = 8
    frames = {"m": "<module>", **{f"f{n}": "factorial" for n in range(1, depth + 1)}}

    def stack(n):
        return " ".join(["m", *(f"f{number}" for number in range(depth, n - 1, -1))])

    first = event("call", "Call factorial with n = 8.", 6, "m", transfer=transfer("f8", site("main.py", 1)))
    steps = [first]
    for n in range(depth, 1, -1):
        steps.append(event("call", f"Call factorial with n = {n - 1}.", 4, stack(n), parameters={"n": str(n)},
                           transfer=transfer(f"f{n - 1}", site("main.py", 1))))
    steps.append(event("step", "1 <= 1 is True.", 2, stack(1), parameters={"n": "1"},
                       condition={"evaluated": "1 <= 1", "result": True}))
    return trace("Recursion", {"main.py": {
        1: "def factorial(n):", 2: "    if n <= 1:", 3: "        return 1",
        4: "    return n * factorial(n - 1)", 6: "answer = factorial(8)",
    }}, frames, steps)


VIEW_CASES = [object_view, object_limits, loop_view, finished_loop, recursion]
