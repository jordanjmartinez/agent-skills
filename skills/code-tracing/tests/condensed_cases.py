"""Hand-checked fixtures for combined handoffs, checks, and condensed repeats."""

from trace_cases import event, site, trace, transfer


def combined_calls():
    outer = {"a": "3", "b": "4"}
    return trace("Combined handoffs", {"main.py": {
        1: "def add(a, b):", 2: "    total = a + b", 3: "    return total",
        5: "def double_sum(a, b):", 6: "    subtotal = add(a, b)",
        7: "    return subtotal * 2", 9: "answer = double_sum(3, 4)",
    }}, {"m": "<module>", "d": "double_sum", "a": "add"}, [
        event("call", "Call double_sum with a = 3 and b = 4.", 9, "m",
              transfer=transfer("d", site("main.py", 5))),
        event("call", "Call add with a = 3 and b = 4.", 6, "m d", parameters=outer,
              transfer=transfer("a", site("main.py", 1))),
        event("step", "3 + 4 is 7, so total = 7.", 2, "m d a", parameters=outer,
              locals={"total": "7"}),
        event("resume", "add returns 7, so subtotal = 7.", 6, "m d", parameters=outer,
              locals={"subtotal": "7"}, receivedBy={"group": "locals", "name": "subtotal"}),
        event("return", "7 * 2 is 14. Return 14 to the module.", 7, "m d", parameters=outer,
              locals={"subtotal": "7"},
              transfer=transfer("m", site("main.py", 9, "double_sum(3, 4)"), "14")),
        event("resume", "answer = 14.", 9, "m", locals={"answer": "14"},
              receivedBy={"group": "locals", "name": "answer"}),
    ])


def firewall(identity, hostname, connected):
    return {
        "text": f"Firewall(hostname={hostname!r}, connected={connected})",
        "object": identity, "state": f"connected={connected}",
    }


def repeated_calls():
    """The second constructor and connect calls follow paths already shown."""
    named = {"text": "Firewall(hostname='FW-01')", "object": "fw-1", "state": "hostname set"}
    first_off, first_on = firewall("fw-1", "FW-01", False), firewall("fw-1", "FW-01", True)
    second_off, second_on = firewall("fw-2", "FW-02", False), firewall("fw-2", "FW-02", True)
    hostname = "'FW-01'"
    return trace("Repeated calls and separate objects", {"main.py": {
        1: "class Firewall:", 2: "    def __init__(self, hostname):",
        3: "        self.hostname = hostname", 4: "        self.connected = False",
        6: "    def connect(self):", 7: "        self.connected = True",
        9: "fw1 = Firewall('FW-01')", 10: "fw2 = Firewall('FW-02')",
        11: "fw1.connect()", 12: "fw2.connect()",
    }}, {"m": "<module>", "i": "Firewall.__init__", "c": "Firewall.connect"}, [
        event("call", "Create a Firewall. Call __init__ with hostname = 'FW-01'.", 9, "m",
              transfer=transfer("i", site("main.py", 2))),
        event("step", "Store 'FW-01' on self.", 3, "m i",
              parameters={"self": named, "hostname": hostname},
              changes=[{"target": "self.hostname", "before": "(unbound)", "after": hostname}]),
        event("step", "Set connected to False on self.", 4, "m i",
              parameters={"self": first_off, "hostname": hostname},
              changes=[{"target": "self.connected", "before": "(unbound)", "after": "False"}]),
        event("resume", "__init__ finishes. fw1 names the new object.", 9, "m",
              locals={"fw1": first_off}, receivedBy={"group": "locals", "name": "fw1"}),
        event("step", "__init__ runs again with 'FW-02'. fw2 names a second object.", 10, "m",
              locals={"fw1": first_off, "fw2": second_off}),
        event("call", "Call connect. Inside it, self is the same object as fw1.", 11, "m",
              locals={"fw1": first_off, "fw2": second_off},
              transfer=transfer("c", site("main.py", 6))),
        event("step", "Set connected to True on fw1.", 7, "m c", parameters={"self": first_on},
              changes=[{"target": "self.connected", "before": "False", "after": "True"}]),
        event("resume", "connect returns None, which is not used.", 11, "m",
              locals={"fw1": first_on, "fw2": second_off}, receivedBy=None),
        event("step", "connect runs again and changes fw2.connected from False to True.", 12, "m",
              locals={"fw1": first_on, "fw2": second_on}),
    ])


def repeated_passes():
    """Passes 3 to 5 reuse the two paths already shown in passes 1 and 2."""
    arguments = {"values": "[2, -1, 3, -4, 5]"}

    def step(text, line, total, n=None, iteration=None, **state):
        bindings = {"total": total}
        if n is not None:
            bindings["n"] = n
        if iteration is not None:
            state["loops"] = [{"label": "Pass", "iteration": iteration, "total": 5}]
        return event("step", text, line, "m p", parameters=arguments, locals=bindings, **state)

    rows = [
        {"iteration": 3, "item": "3", "value": "3",
         "outcome": "3 > 0 is True. total goes from 2 to 5.", "location": site("main.py", 5)},
        {"iteration": 4, "item": "-4", "value": "-4",
         "outcome": "-4 > 0 is False. total stays 5.", "location": site("main.py", 4)},
        {"iteration": 5, "item": "5", "value": "5",
         "outcome": "5 > 0 is True. total goes from 5 to 10.", "location": site("main.py", 5)},
    ]
    return trace("Condensed passes", {"main.py": {
        1: "def positives(values):", 2: "    total = 0", 3: "    for n in values:",
        4: "        if n > 0:", 5: "            total += n", 6: "    return total",
        8: "answer = positives([2, -1, 3, -4, 5])",
    }}, {"m": "<module>", "p": "positives"}, [
        event("call", "Call positives with values = [2, -1, 3, -4, 5].", 8, "m",
              transfer=transfer("p", site("main.py", 1))),
        step("total = 0.", 2, "0"),
        step("Start pass 1. n = 2.", 3, "0", "2", 1),
        step("Run the addition.", 4, "0", "2", 1, condition={"evaluated": "2 > 0", "result": True}),
        step("Add 2. total goes from 0 to 2.", 5, "2", "2", 1),
        step("Start pass 2. n = -1.", 3, "2", "-1", 2),
        step("Skip the addition.", 4, "2", "-1", 2,
             condition={"evaluated": "-1 > 0", "result": False}),
        step("Passes 3 to 5 repeat the two paths already shown.", 5, "10", "5", 5, iterations=rows),
        step("The list has no more items, so the loop ends.", 3, "10", "5"),
        event("resume", "positives returns 10, so answer = 10.", 8, "m", locals={"answer": "10"},
              receivedBy={"group": "locals", "name": "answer"}),
    ])


def direct_error():
    error = "ValueError('port must be positive')"
    return trace("Error passes through a waiting caller", {"main.py": {
        1: "def check(port):", 2: "    if not isinstance(port, int):", 3: "        raise TypeError('port')",
        4: "    if port > 65535:", 5: "        raise ValueError('port is too large')",
        6: "    if port < 1:", 7: "        raise ValueError('port must be positive')",
        9: "def load(port):", 10: "    check(port)", 12: "try:", 13: "    load(0)",
        14: "except ValueError as error:", 15: "    answer = str(error)",
    }}, {"m": "<module>", "l": "load", "c": "check"}, [
        event("call", "Call load with port = 0.", 13, "m", transfer=transfer("l", site("main.py", 9))),
        event("call", "Call check with port = 0.", 10, "m l", parameters={"port": "0"},
              transfer=transfer("c", site("main.py", 1))),
        event("step", "Line 2: not isinstance(0, int) is False. Line 4: 0 > 65535 is False.", 4,
              "m l c", parameters={"port": "0"}, condition={"evaluated": "0 > 65535", "result": False}),
        event("step", "0 < 1 is True, so run the error line.", 6, "m l c", parameters={"port": "0"},
              condition={"evaluated": "0 < 1", "result": True}),
        event("raise", "Raise ValueError. It leaves check and load. The module handles it.", 7,
              "m l c", parameters={"port": "0"}, transfer=transfer("m", site("main.py", 14), error)),
        event("handler", "The except clause matches. error names the ValueError.", 14, "m",
              locals={"error": error}),
        event("step", "answer = 'port must be positive'.", 15, "m",
              locals={"error": error, "answer": "'port must be positive'"}),
    ])


def separate_handoffs():
    """A filled-in default and a finally block keep their handoffs separate."""
    arguments = {"log": {"text": "[]", "object": "log", "state": "empty"}, "retries": "3"}
    closed = {"text": "['closed']", "object": "log", "state": "one item"}
    after = {**arguments, "log": closed}
    receiver = site("main.py", 8, "fetch(log)")
    return trace("Default argument and finally", {"main.py": {
        1: "def fetch(log, retries=3):", 2: "    try:", 3: "        return retries * 10",
        4: "    finally:", 5: "        log.append('closed')", 7: "log = []",
        8: "answer = fetch(log)",
    }}, {"m": "<module>", "f": "fetch"}, [
        event("step", "log names a new empty list.", 7, "m", locals={"log": arguments["log"]}),
        event("call", "Call fetch with the list.", 8, "m", locals={"log": arguments["log"]},
              transfer=transfer("f", site("main.py", 1))),
        event("entry", "retries was not passed, so it takes its default, 3.", 1, "m f",
              parameters=arguments),
        event("step", "3 * 10 is 30. The finally block runs before fetch returns.", 3, "m f",
              parameters=arguments, other={"pending return": "30"}),
        event("step", "Append 'closed' to log.", 5, "m f", parameters=after,
              other={"pending return": "30"}),
        event("return", "Return 30 to the module.", 3, "m f", parameters=after,
              transfer=transfer("m", receiver, "30")),
        event("resume", "answer = 30.", 8, "m", locals={"log": closed, "answer": "30"},
              receivedBy={"group": "locals", "name": "answer"}),
    ])


CONDENSED_CASES = [combined_calls, repeated_calls, repeated_passes, direct_error, separate_handoffs]
