---
name: tdd
description: Use for test-first feature development and bug fixes, including red-green cycles and workflows that call for TDD.
---

# Test-Driven Development

## Choose the test boundary

Use the public interface that exposes the behavior under test. Reuse a
boundary agreed with the user or specified in the approved plan. When the
boundary is open, propose one, explain what it can verify, and get agreement
before writing tests. Reuse that agreement across cycles at the same boundary.

Consult the project glossary and applicable ADRs for terminology and
constraints.

## Run one red-green cycle per behavior

1. **Red.** Write one test for the next observable behavior. Run it and
   verify it fails for the intended reason before changing the implementation.
   If it already passes, check whether it exercises the intended behavior
   before selecting the next gap.
2. **Green.** Make the smallest implementation change that satisfies the test.
   Rerun it and verify it passes before starting the next behavior.

Leave discretionary refactoring for a separate, authorized simplification pass.

See [Testing Guide](references/TESTING-GUIDE.md) when choosing what to assert or how to
derive the expected result. See [Mocking Guide](references/MOCKING-GUIDE.md) when deciding
whether to substitute a dependency.
