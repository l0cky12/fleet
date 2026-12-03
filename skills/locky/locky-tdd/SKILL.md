---
name: locky-tdd
description: "Reproduce a behavior bug with a test before fixing it."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/tdd (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Choose a cheap test that observes what the owner cares about. Run it first and confirm it fails for the intended reason. Make the smallest fix, rerun the test, then run nearby checks. Report the original failure and the passing result. Use a safe manual reproduction when there is no cheap automatic test.
