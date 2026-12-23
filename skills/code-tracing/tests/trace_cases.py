"""Hand-checked trace fixtures. The embedded target source is data only."""


def site(file, line, expression=None, *, column=None):
    location = {"file": file, "line": line}
    if expression is not None:
        location["expression"] = expression
    if column is not None:
        location["column"] = column
    return location


def transfer(to, location, value=None):
    result = {"to": to, "location": location}
    if value is not None:
        result["value"] = value
    return result


def event(kind, detail, line, stack, *, file="main.py", **state):
    return {
        "kind": kind, "title": detail, "explanation": detail,
        "location": site(file, line), "stack": stack.split(),
        "provenance": "inferred", **state,
    }


def trace(title, files, frames, steps):
    return {
        "version": 1,
        "title": title,
        "files": {
            path: {str(line): source for line, source in lines.items()}
            for path, lines in files.items()
        },
        "frames": {key: {"name": name} for key, name in frames.items()},
        "steps": steps,
    }


def simple():
    args = {"a": "3", "b": "4"}
    return trace("Simple add", {"main.py": {
        5: "def add(a, b):", 6: "    total = a + b", 7: "    return total",
        10: "answer = add(3, 4)",
    }}, {"m": "<module>", "a": "add"}, [
        event("call", "Pass 3 and 4 to add", 10, "m",
              transfer=transfer("a", site("main.py", 5))),
        event("entry", "Bind a and b", 5, "m a", parameters=args),
        event("step", "Store total = 7", 6, "m a", parameters=args, locals={"total": "7"}),
        event("return", "Return 7 to add(3, 4)", 7, "m a", parameters=args,
              locals={"total": "7"}, transfer=transfer("m", site("main.py", 10, "add(3, 4)"), "7")),
        event("resume", "Store answer = 7", 10, "m", locals={"answer": "7"}),
    ])


def nested():
    first = site("main.py", 6, "add(a, b)", column=13)
    second = site("main.py", 6, "add(a, b)", column=25)
    args_outer = {"a": "3", "b": "4"}
    return trace("Two calls on one line", {"main.py": {
        1: "def add(a, b):", 2: "    return a + b",
        5: "def combine(a, b):", 6: "    total = add(a, b) + add(a, b)",
        7: "    return total", 9: "answer = combine(3, 4)",
    }}, {"m": "<module>", "c": "combine", "a1": "add", "a2": "add"}, [
        event("call", "Pass inputs to combine", 9, "m", transfer=transfer("c", site("main.py", 5))),
        event("entry", "Bind combine parameters", 5, "m c", parameters=args_outer),
        event("call", "Call the left operand first", 6, "m c", parameters=args_outer,
              transfer=transfer("a1", site("main.py", 1))),
        event("entry", "Bind a = 3 and b = 4", 1, "m c a1", parameters=args_outer),
        event("return", "Return 7 to the left operand", 2, "m c a1", parameters=args_outer,
              transfer=transfer("c", first, "7")),
        event("resume", "Resume combine with 7 as the left operand", 6, "m c",
              parameters=args_outer),
        event("call", "Call the right operand", 6, "m c", parameters=args_outer,
              transfer=transfer("a2", site("main.py", 1))),
        event("entry", "Bind a = 3 and b = 4 in a separate call", 1, "m c a2",
              parameters=args_outer),
        event("return", "Return 7 to the right operand", 2, "m c a2", parameters=args_outer,
              transfer=transfer("c", second, "7")),
        event("resume", "Finish the assignment to total", 6, "m c", parameters=args_outer,
              locals={"total": "14"}),
        event("return", "Return 14 to combine(3, 4)", 7, "m c", parameters=args_outer,
              locals={"total": "14"},
              transfer=transfer("m", site("main.py", 9, "combine(3, 4)"), "14")),
        event("resume", "Store answer = 14", 9, "m", locals={"answer": "14"}),
    ])


def loop():
    args = {"values": "[2, -1, 3]"}
    first = {"total": "0", "n": "2"}
    second = {"total": "2", "n": "-1"}
    third = {"total": "2", "n": "3"}
    final = {"total": "5", "n": "3"}
    return trace("Loop and branch", {"main.py": {
        1: "def positives(values):", 2: "    total = 0", 3: "    for n in values:",
        4: "        if n > 0:", 5: "            total += n", 6: "    return total",
        8: "answer = positives([2, -1, 3])",
    }}, {"m": "<module>", "p": "positives"}, [
        event("call", "Pass the list", 8, "m", transfer=transfer("p", site("main.py", 1))),
        event("entry", "Bind values", 1, "m p", parameters=args),
        event("step", "Initialize total", 2, "m p", parameters=args, locals={"total": "0"}),
        event("step", "Bind n = 2", 3, "m p", parameters=args, locals=first),
        event("step", "2 > 0 is true", 4, "m p", parameters=args, locals=first),
        event("step", "Add 2", 5, "m p", parameters=args, locals={**first, "total": "2"}),
        event("step", "Bind n = -1", 3, "m p", parameters=args, locals=second),
        event("step", "-1 > 0 is false. Skip the body.", 4, "m p", parameters=args, locals=second),
        event("step", "Bind n = 3", 3, "m p", parameters=args, locals=third),
        event("step", "3 > 0 is true", 4, "m p", parameters=args, locals=third),
        event("step", "Add 3", 5, "m p", parameters=args, locals=final),
        event("step", "Exit after the list is exhausted", 3, "m p", parameters=args, locals=final),
        event("return", "Return 5", 6, "m p", parameters=args, locals=final,
              transfer=transfer("m", site("main.py", 8, "positives([2, -1, 3])"), "5")),
        event("resume", "Store answer = 5", 8, "m", locals={"answer": "5"}),
    ])


def mutation():
    before = {"text": "Counter(counts={'hits': 0})", "object": "counter"}
    after = {"text": "Counter(counts={'hits': 1})", "object": "counter"}
    return trace("Method mutates dictionary", {"main.py": {
        1: "class Counter:", 2: "    def __init__(self):", 3: "        self.counts = {'hits': 0}",
        4: "    def hit(self):", 5: "        self.counts['hits'] += 1",
        7: "counter = Counter()", 8: "alias = counter", 9: "answer = counter.hit()",
    }}, {"m": "<module>", "h": "Counter.hit"}, [
        event("call", "Call hit with counter as self", 9, "m",
              locals={"counter": before, "alias": before}, transfer=transfer("h", site("main.py", 4))),
        event("entry", "Bind self", 4, "m h", parameters={"self": before}),
        event("step", "Increment the hits entry", 5, "m h", parameters={"self": after},
              changes=[
                  {"target": "self.counts['hits']", "before": "0", "after": "1"},
                  {
                      "target": "self.counts",
                      "before": {"text": "{'hits': 0}", "display": {
                          "summary": "Dictionary · 1 entry", "detail": "{\n    'hits': 0\n}",
                      }},
                      "after": {"text": "{'hits': 1}", "display": {
                          "summary": "Dictionary · 1 entry", "detail": "{\n    'hits': 1\n}",
                      }},
                  },
              ]),
        event("return", "Return None implicitly", 5, "m h", parameters={"self": after},
              transfer=transfer("m", site("main.py", 9, "counter.hit()"), "None")),
        event("resume", "Both aliases see the same mutation", 9, "m",
              locals={"counter": after, "alias": after, "answer": "None"}),
    ])


def exception():
    exception_value = "ValueError('bad')"
    handler = site("main.py", 8)
    return trace("Exception crosses a call", {"main.py": {
        1: "def fail():", 2: "    raise ValueError('bad')",
        5: "def recover():", 6: "    try:", 7: "        fail()",
        8: "    except ValueError as error:", 9: "        return 0",
        11: "answer = recover()",
    }}, {"m": "<module>", "r": "recover", "f": "fail"}, [
        event("call", "Call recover", 11, "m", transfer=transfer("r", site("main.py", 5))),
        event("entry", "Enter recover", 5, "m r"),
        event("call", "Call fail inside try", 7, "m r", transfer=transfer("f", site("main.py", 1))),
        event("entry", "Enter fail", 1, "m r f"),
        event("raise", "Raise ValueError", 2, "m r f", transfer=transfer("r", handler, exception_value)),
        event("unwind", "Unwind fail to its caller", 2, "m r f",
              transfer=transfer("r", handler, exception_value)),
        event("handler", "Bind the exception in recover", 8, "m r", locals={"error": exception_value}),
        event("return", "Return fallback 0", 9, "m r", locals={"error": exception_value},
              transfer=transfer("m", site("main.py", 11, "recover()"), "0")),
        event("resume", "Store answer = 0", 11, "m", locals={"answer": "0"}),
    ])


def multiple_files():
    return trace("Call across files", {
        "main.py": {1: "from helper import double", 14: "answer = double(6)"},
        "helper.py": {30: "def double(n):", 31: "    return n * 2"},
    }, {"m": "<module>", "d": "double"}, [
        event("call", "Call helper.double", 14, "m", transfer=transfer("d", site("helper.py", 30))),
        event("entry", "Bind n in helper.py", 30, "m d", file="helper.py", parameters={"n": "6"}),
        event("return", "Send 12 back to main.py", 31, "m d", file="helper.py",
              parameters={"n": "6"}, transfer=transfer("m", site("main.py", 14, "double(6)"), "12")),
        event("resume", "Store answer = 12", 14, "m", locals={"answer": "12"}),
    ])


CASES = [simple, nested, loop, mutation, exception, multiple_files]


def double_sum():
    args = {"a": "3", "b": "4"}
    caller = {"m": "<module>", "d": "double_sum", "a": "add"}
    outer_return = site("main.py", 9, "double_sum(3, 4)")
    inner_return = site("main.py", 6, "add(a, b)")
    return trace("double_sum(3, 4)", {"main.py": {
        1: "def add(a, b):", 2: "    total = a + b", 3: "    return total",
        4: "", 5: "def double_sum(a, b):", 6: "    subtotal = add(a, b)",
        7: "    return subtotal * 2", 8: "", 9: "result = double_sum(3, 4)",
    }}, caller, [
        event("call", "Call double_sum", 9, "m", transfer=transfer("d", site("main.py", 5)),
              explanation="The assignment waits until double_sum returns."),
        event("entry", "Enter double_sum", 5, "m d", parameters=args,
              explanation="Python binds the arguments and starts the function."),
        event("call", "Call add", 6, "m d", parameters=args,
              transfer=transfer("a", site("main.py", 1)),
              explanation="double_sum waits for the sum before it assigns subtotal."),
        event("entry", "Enter add", 1, "m d a", parameters=args,
              explanation="This call has its own parameters. The caller keeps its values."),
        event("step", "Store the sum", 2, "m d a", parameters=args, locals={"total": "7"},
              explanation="The sum is ready to return."),
        event("return", "Return to double_sum", 3, "m d a", parameters=args, locals={"total": "7"},
              transfer=transfer("d", inner_return, "7"),
              explanation="The waiting call receives the sum."),
        event("resume", "Resume double_sum", 6, "m d", parameters=args, locals={"subtotal": "7"},
              receivedBy={"group": "locals", "name": "subtotal"},
              explanation="The paused assignment finishes. Python can now double the sum."),
        event("return", "Return to the module", 7, "m d", parameters=args, locals={"subtotal": "7"},
              transfer=transfer("m", outer_return, "14"),
              explanation="Python doubles the subtotal and returns to the original call."),
        event("resume", "Resume the module", 9, "m", locals={"result": "14"},
              receivedBy={"group": "locals", "name": "result"},
              explanation="The original assignment finishes."),
    ])
