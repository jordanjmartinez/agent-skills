"""Inferred trace fixtures for the VPN validation example."""

from textwrap import indent

from trace_cases import event, site, trace, transfer


VALIDATOR = "sql-practice/vpn_inventory_validation.py"
CALLER = "sql-practice/vpn_inventory_db.py"
RETURN_SITE = site(CALLER, 22, "validate_endpoint_batch(batch)")
SOURCE = {
    CALLER: {
        2: "from vpn_inventory_validation import validate_endpoint_batch",
        21: "def store_endpoint_batch(database_path: str, batch: list[dict[str, str]]) -> None:",
        22: "    validate_endpoint_batch(batch)",
        23: "    connection = sqlite3.connect(database_path)",
    },
    VALIDATOR: {
        3: "def validate_endpoint_batch(batch: object) -> None:",
        4: "    if not isinstance(batch, list):",
        5: "        raise ValueError('Endpoint batch must be a list')",
        6: "    for record in batch:",
        7: "        if not isinstance(record, dict):",
        8: "            raise ValueError('Endpoint record must be a dictionary')",
        9: "        for field in ['hostname', 'client', 'gateway', 'status']:",
        10: "            value = record.get(field)",
        11: "            if not isinstance(value, str):",
        12: "                raise ValueError(f'Endpoint record must contain {field} field as a string')",
        13: "            if value is None or value.strip() == '':",
        14: "                raise ValueError(f'Endpoint record must contain {field} field as a non-empty string')",
    },
}


def dictionary_display(value):
    entries = ",\n".join(f"    {key!r}: {item!r}" for key, item in value.items())
    return "{\n" + entries + "\n}"


def expandable(value, identity, summary):
    detail = dictionary_display(value) if isinstance(value, dict) else (
        "[\n" + ",\n".join(indent(dictionary_display(item), "    ") for item in value) + "\n]"
    )
    return {
        "text": repr(value), "object": identity,
        "display": {"summary": summary, "detail": detail},
    }


def vpn_trace(client="Example Client"):
    record = {
        "hostname": "vpn-demo-01", "client": client,
        "gateway": "gateway.example", "status": "active",
    }
    batch = expandable([record], "batch-1", "List · 1 item")
    record_value = expandable(record, "record-1", "Dictionary · 4 entries")
    caller_arguments = {"database_path": "'example.db'", "batch": batch}
    caller_stack = "store"
    stack = "store validate"
    record_loop = {"label": "Record", "iteration": 1, "total": 1}
    validator_arguments = {"batch": batch}

    def step(title, explanation, line, *, locals=None, field=None, in_record=False, **data):
        loops = []
        if in_record or field is not None:
            loops.append(record_loop)
        if field is not None:
            loops.append({"label": "Field", "iteration": field, "total": 4})
        return event(
            data.pop("kind", "step"), title, line, stack, file=VALIDATOR,
            explanation=explanation, parameters=validator_arguments, locals=locals or {},
            loops=loops, **data,
        )

    record_locals = {"record": record_value}
    caller_event = event(
        "call", "Call the validator", 22, caller_stack, file=CALLER,
        explanation="The caller waits before it opens the database.", parameters=caller_arguments,
        transfer={
            **transfer("validate", site(VALIDATOR, 3)),
            "arguments": [{"label": "batch", "value": batch}],
        },
    )
    steps = [
        caller_event,
        step("Bind the batch parameter", "The validator uses the same list as the caller.", 3, kind="entry"),
        step("Check the batch type", "Skip the error branch. Start the record loop.", 4,
             condition={"evaluated": "not isinstance(batch, list)", "result": False}),
        step("Select the first record", "Check the record before you read its fields.", 6,
             locals=record_locals, in_record=True),
        step("Check the record type", "Skip the error branch. Start the field loop.", 7,
             locals=record_locals, in_record=True,
             condition={"evaluated": "not isinstance(record, dict)", "result": False}),
    ]

    def field_steps(index, name, value, previous=None):
        binding = {**record_locals, "field": repr(name)}
        current = {**binding, "value": repr(value)}
        type_error = not isinstance(value, str)
        steps = [
            step("Select " + name, "Read this field from the record next.", 9, field=index,
                 locals=binding if previous is None else {**binding, "value": repr(previous)}),
            step("Read " + name, "The lookup leaves the record unchanged.", 10,
                 field=index, locals=current),
            step("Check the " + name + " type",
                 "Take the error branch." if type_error else "Continue to the blank check.", 11,
                 field=index, locals=current,
                 condition={"evaluated": f"not isinstance({value!r}, str)", "result": type_error}),
        ]
        if not type_error:
            empty = not value.strip()
            explanation = "Take the error branch." if empty else "Skip the error branch."
            steps.append(step(
                "Check for a blank " + name, explanation, 13, field=index, locals=current,
                condition={"evaluated": f"{value!r} is None or {value!r}.strip() == ''", "result": empty},
            ))
        return steps, current

    first, first_locals = field_steps(1, "hostname", record["hostname"])
    steps.extend(first)
    if client != "Example Client":
        alternate, current = field_steps(2, "client", client, record["hostname"])
        steps.extend(alternate)
        blank = isinstance(client, str)
        error_line = 14 if blank else 12
        requirement = "a non-empty string" if blank else "a string"
        exception = f"ValueError('Endpoint record must contain client field as {requirement}')"
        steps.extend([
            step("Raise the validation error", "Exit the field and record loops.", error_line,
                 kind="raise", locals=current, field=2,
                 transfer=transfer("store", RETURN_SITE, exception)),
            event("unwind", "Propagate the error", 22, caller_stack, file=CALLER,
                  explanation="The caller exits before it opens the database.", parameters=caller_arguments,
                  transfer={"outcome": "unhandled", "value": exception}),
        ])
    else:
        fields = ["client", "gateway", "status"]
        current = {**first_locals, "field": "'status'", "value": "'active'"}
        rows = [
            {"iteration": index, "item": field, "value": repr(record[field]),
             "outcome": "String check passes. Blank check is false.",
             "location": site(VALIDATOR, 13)}
            for index, field in enumerate(fields, start=2)
        ]
        steps.extend([
            step("Check the remaining fields", "Each field follows the same path as hostname.", 13,
                 locals=current, field=4, iterations=rows),
            step("Finish the field loop", "Check for another record.", 9,
                 locals=current, in_record=True),
            step("Finish the record loop", "The validator reaches the end of the function.", 6,
                 locals=current),
            step("Return to the caller", "The caller receives the result at the original call.", 6,
                 kind="return", locals=current, transfer=transfer("store", RETURN_SITE, "None")),
            event("resume", "Resume the caller", 22, caller_stack, file=CALLER,
                  explanation="The caller discards the result. The trace ends before the database opens.",
                  parameters=caller_arguments),
        ])
    return trace("Validate one example endpoint", SOURCE, {
        "store": "store_endpoint_batch", "validate": "validate_endpoint_batch",
    }, steps)


def vpn_compact():
    return vpn_trace()


def vpn_blank():
    return vpn_trace("  ")


def vpn_nonstr():
    return vpn_trace(42)
