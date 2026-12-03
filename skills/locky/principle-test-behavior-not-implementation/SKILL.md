---
name: principle-test-behavior-not-implementation
description: "Test the result a user, service, or caller can observe."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/principle-test-behavior-not-implementation (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Drive the real public action and check its output or side effect. Avoid tying the check to private functions, exact internal calls, or implementation order unless that order is the contract. Work out the expected value from the requirement, never by calling the code under test. Check the error type callers rely on, not the message. Prove the check catches wrong behavior: break the behavior and the test must fail. Change only the internals and it must still pass.
