# Testing Guide

## Assert an observable outcome

Choose one behavior per test. Use as many assertions as needed to describe
that outcome. Exercise the public interface at the agreed test boundary.

For example, if the contract is that a created user becomes retrievable, read
it through the public API:

```text
created = users.create({name: "Alice"})
retrieved = users.get(created.id)
assert retrieved.id equals created.id
assert retrieved.name equals "Alice"
```

A backing table query couples this API test to storage details. For a repository
or storage adapter test, exercise the persistence behavior through that
boundary's own contract. Assert call counts or order when they are part of the
promised effect, such as preventing duplicate external writes.

## Derive the expected value independently

Use the specification, a worked example, or a known value. Repeating the
production calculation in the test can reproduce the same defect.

```text
assert calculate_total([10, 5]) equals 15
```
