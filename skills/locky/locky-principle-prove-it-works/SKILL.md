---
name: locky-principle-prove-it-works
description: "Prove the result by checking what the owner will actually use."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/principle-prove-it-works (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Turn the owner's done condition into a direct check. Run the real command or open the real result. Inspect the value, any side effects, and the exit status. A file timestamp, cached result, or successful compile is insufficient proof of user behavior. When a check fails, confirm the observed mismatch matches your prediction. Report the evidence and any gap.
