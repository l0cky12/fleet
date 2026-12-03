---
name: locky-maintain-formal-verification-skill
description: "Check that a saved proof still matches today's code."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/maintain-formal-verification-skill (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Read the saved rule, model, and covered revision. Find changed or moved code and new paths that can change the guarded state. Compare their real behavior with the model. Rerun the check and distinguish a stale model from a product bug. Before recording a new verified revision, prove the updated check catches a deliberate fault in a disposable copy. Report any violation and the bounds you checked.
