# Simplification Patterns

Use the signals to find candidates and the Python examples to judge them.
Check the actual callers, edge cases, and project conventions before applying
a pattern.

## Signals

These cover code that is hard to read. For design problems such as unclear
names, duplicated logic, needless wrappers, and speculative abstractions, use
the [Fowler smell baseline](../../code-review/references/SMELL-BASELINE.md).
Where it suggests removing unused parameters, hooks, or other functionality,
treat that as dead code to propose.

| Signal | Usual response |
|---|---|
| Nested conditions hide the successful path | Use early returns |
| A dense expression or comprehension does several jobs | Use a plain loop or named steps |
| Small single-use private helpers make the reader jump around | Inline the ones whose names add no meaning |
| A comment repeats the code | Remove it. Keep comments that give a reason |
| A value has a generic name such as `data` or `result` | Name what it holds |
| Code looks unreachable or unused | Search callers and dynamic uses, then propose it as dead code |
| A default, fallback, broad `except`, or check looks unnecessary | Keep it, including when rewriting the expression around it, and raise it with the owner |

## Simplify

### Flatten nested validation

Before

```python
def read_rule_name(rule: dict[str, str] | None) -> str:
    if rule is not None:
        if "name" in rule:
            return rule["name"]
        else:
            raise ValueError("Rule name is missing")
    else:
        raise TypeError("Rule is required")
```

After

```python
def read_rule_name(rule: dict[str, str] | None) -> str:
    if rule is None:
        raise TypeError("Rule is required")
    if "name" not in rule:
        raise ValueError("Rule name is missing")
    return rule["name"]
```

The successful path is easier to find. Both versions validate in the same
order and preserve the exception types, messages, and acceptance of an
empty name.

### Unpack a dense comprehension

Before

```python
def count_down_tunnels(devices: list[dict]) -> dict[str, int]:
    return {d["site"]: sum(1 for t in d["tunnels"] if t["state"] != "up")
            for d in devices if any(t["state"] != "up" for t in d["tunnels"])}
```

After

```python
def count_down_tunnels(devices: list[dict]) -> dict[str, int]:
    down_by_site = {}
    for device in devices:
        tunnels = device["tunnels"]
        if not any(tunnel["state"] != "up" for tunnel in tunnels):
            continue
        site = device["site"]
        down_by_site[site] = sum(1 for tunnel in tunnels if tunnel["state"] != "up")
    return down_by_site
```

The longer version runs in reading order. Both versions omit sites with no
down tunnels and keep the last count when a site repeats. The two "not up"
checks stay separate because merging them would change which error a
malformed device raises first.

## Ask the owner

### Report a fallback that hides failures

```python
def load_devices(path: Path) -> list[dict]:
    try:
        return json.loads(path.read_text())
    except Exception:
        return []
```

A missing or corrupt file looks the same as an empty inventory. Removing the
handler would make the code clearer and would also make callers fail where
they now continue. Report the location, what the handler hides, and what
would change without it.

## Propose as dead code

### Keep an unused parameter

```python
def classify(latency_ms: int, limit_ms: int | None = None) -> str:
    limit = 200 if limit_ms is None else limit_ms
    return "ok" if latency_ms < limit else "slow"
```

Every known caller omits `limit_ms`. Replacing it with a constant would read
more easily, and the function could no longer accept a custom limit. Keep the
parameter, simplify the code around it, and propose the removal separately.

## Leave alone

### Keep a helper that names a rule

Keep the helper when multiple callers need the same decision.

```python
def requires_change_approval(rule: Rule) -> bool:
    return rule.environment == "production" and not rule.emergency


def next_step(rule: Rule) -> str:
    if requires_change_approval(rule):
        return "request approval"
    return "schedule change"
```

Inlining the condition into each caller makes readers work out the policy
each time and gives callers separate copies that can drift. The helper
names the decision and keeps the policy in one place.

### Keep meaningful values distinct

The existing expression uses the default only when the limit is absent.

```python
effective_limit = default_limit if limit is None else limit
```

This shorter version also uses the default when the limit is zero.

```python
effective_limit = limit or default_limit
```

If zero is valid, keep the explicit check. Test both `None` and `0` when
the existing tests leave that distinction uncovered.
