---
name: locky-principle-laziness-protocol
description: "Prefer the smallest change that solves the whole problem."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/principle-laziness-protocol (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Try removing the cause or reusing the current path before adding a layer, option, or dependency. Keep existing behavior that callers rely on. Compare the result with the user's done condition and run the relevant check.
