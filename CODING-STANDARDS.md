# Coding Standards

Write professional, idiomatic code that an engineer can understand, review,
debug, and maintain. Simplicity must preserve correctness and security.

Use conventional language features when they express the logic clearly. Added
complexity must provide concrete benefits in performance, reliability, security,
maintainability, or scalability over simpler alternatives. Make consequential
trade-offs clear.

Follow established repository and language conventions. Treat stated
preferences as defaults. In review, distinguish requirements from preferences
and explain the tradeoff when suggesting a different working pattern.

## Readability and Naming

- Keep control flow and data transformations easy to trace. Use early returns
  where they reduce nesting and clarify the successful path.
- Use straightforward expressions. Break dense comprehensions, nested decisions,
  long method chains, or complex transformations into named intermediate steps
  when that makes the logic easier to follow.
- Use descriptive names and consistent domain terminology. Prefer verbs for
  functions and nouns for data; use abbreviations or single-character names only
  when conventional and immediately understandable.
- Name intermediate values for what they represent. Optimize for comprehension
  rather than fewer lines.

## Functions and Modules

- Give each function a coherent responsibility. Make inputs, outputs, and side
  effects apparent; keep parameters relevant to its purpose.
- Prefer returning results over modifying external state. Make necessary
  mutations explicit.
- Preserve working implementation patterns when extending code. Tie structural
  changes to a concrete problem in the current task and discuss discretionary
  restructuring separately.
- Extract a function when it solves a specific problem with cohesion,
  readability, reuse, or testing. Keep a coherent sequence together when
  splitting it would force readers to chase trivial helpers.
- Keep related behavior together behind simple interfaces that hide
  implementation details.
- Use a class, wrapper, dependency, or unfamiliar technique when you can
  explain the concrete problem it solves. Prefer composition over complex
  inheritance.
- Separate external integrations from core logic when it improves clarity or
  testability.

## Comments and Documentation

- Use names and structure to explain mechanics. Comments should explain
  non-obvious logic, business rules, API or protocol assumptions, security
  constraints, error-handling decisions, and the reasons behind design choices.
  Simplify confusing code before relying on comments to explain it.
- Document meaningful public interfaces and modules using the project's
  conventions, including Python docstrings where applicable. Describe important
  inputs, outputs, behavior, and side effects.

## Python

- Follow PEP 8; prefer explicit imports.
- Use type hints for meaningful function interfaces and standard data structures
  where sufficient.
- Prefer `pathlib` for filesystem paths.
- Prefer sequential execution by default.

## Error Handling and Diagnostics

- Catch specific exceptions where meaningful handling or recovery is possible.
  Broad handlers need a concrete purpose and must preserve diagnostic context;
  failures must remain visible.
- Distinguish recoverable failures from fatal ones. Provide actionable error
  messages with enough context to diagnose the cause.
- Release resources reliably on success and failure, using mechanisms such as
  Python context managers.
- Scale safeguards and diagnostics to the impact of failure. For a local
  read-only audit, clear warnings and an exit status may be enough. Prefer
  structured logging when operators need to reconstruct the outcome of a
  production job, including what was attempted, what succeeded, and what
  failed.

## API and Network Automation

- Keep request construction understandable and authentication and configuration
  separate from core logic.
- Configure appropriate connection and request timeouts.
- Validate responses at system boundaries, distinguishing missing, invalid, and
  unknown values.
- Handle relevant HTTP failures explicitly and support pagination when required.
- Make retry conditions explicit and justified. Retry state-changing operations
  only when repeat execution is known to be safe.
- Make state-changing operations identifiable and prefer idempotent operations
  where appropriate.

## Security

- Use secure defaults and least privilege; preserve required security controls.
- Keep credentials, secrets, and tokens out of source code. Protect them and
  confidential information in logs and outputs.
- Validate untrusted inputs at system boundaries.
- Preserve environment and tenant isolation.

## Testing

- Test observable behavior through public interfaces. Keep tests readable,
  deterministic, and isolated.
- Mock external system boundaries when necessary, rather than internal
  implementation details.
- Cover meaningful success, failure, and boundary conditions. Add regression
  tests for confirmed defects when feasible.
- Use synthetic or sanitized test data.
