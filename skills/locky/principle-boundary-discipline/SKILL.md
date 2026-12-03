---
name: principle-boundary-discipline
description: "Check incoming data where it first enters a system."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/principle-boundary-discipline (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Trace inputs from the browser, config, network, or command line. Check and normalize them at entry, then pass the checked version through. Turn raw data into the program's own types there, and keep transport or framework types out of the rest of the code. Keep the core rules in plain functions and the code that calls them thin. Keep errors understandable and avoid repeating the same checks throughout the app. Verify one accepted input and one correctly rejected input.
