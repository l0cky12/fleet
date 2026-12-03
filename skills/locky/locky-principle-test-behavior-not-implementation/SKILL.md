---
name: locky-principle-test-behavior-not-implementation
description: "Test the result a user, service, or caller can observe."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/principle-test-behavior-not-implementation (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Drive the real public action and check its output or side effect. Avoid tying the check to private functions, exact internal calls, or implementation order unless that order is the contract. Prove the check catches wrong behavior.
