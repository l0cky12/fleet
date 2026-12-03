---
name: locky-principle-boundary-discipline
description: "Check incoming data where it first enters a system."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/principle-boundary-discipline (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Trace inputs from the browser, config, network, or command line. Check and normalize them at entry, then pass the checked version through. Keep errors understandable and avoid repeating the same checks throughout the app. Verify one accepted input and one correctly rejected input.
