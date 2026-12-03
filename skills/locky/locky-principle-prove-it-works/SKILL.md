---
name: locky-principle-prove-it-works
description: "Prove the result by checking what the owner will actually use."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/principle-prove-it-works (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Turn the user's done condition into a direct check. Run the real command or open the real result. Inspect the value and exit status. When a check fails, distinguish a broken check from a broken result. Report the observed proof and anything still unverified.
