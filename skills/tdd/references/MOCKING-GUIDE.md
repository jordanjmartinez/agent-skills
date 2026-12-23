# Mocking Guide

## Choose a dependency to substitute

Exercise the real public interface at the agreed test boundary. If an
external or nondeterministic dependency makes the test unsafe, unreliable,
or hard to isolate, substitute it at the integration boundary. A
project-owned adapter can define that boundary. Keep internal collaborators
real so the test can survive changes to their implementation.

Use a real isolated dependency when its behavior matters to the test. For
example, use a test database for transaction or constraint behavior and a
controlled payment gateway substitute for how checkout handles a decline.

## Use an existing way to pass the dependency

Follow the project's injection or configuration convention. For example,
construct checkout with a payment gateway that returns a known decline, then
check the outcome through the checkout interface:

```text
checkout = Checkout(payment_gateway = gateway_that_declines)
result = checkout.submit(cart)
assert result.status equals "declined"
```
