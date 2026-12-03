---
name: locky-tdd
description: "Reproduce a behavior bug with a test before fixing it."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/tdd (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Choose a cheap test that observes what the owner cares about. Run it before editing the implementation. Confirm the failure shows the expected mismatch. Use a safe manual reproduction if an automated test would need a brittle mock or costly setup.

Make the smallest fix. Keep existing assertions unless the agreed behavior changed. Rerun the same check and relevant nearby checks. Report the observed failure and the passing result.
