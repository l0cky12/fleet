---
name: locky-statechart
description: "Draw the states a process moves through and check which rules can fail."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/statechart (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Trace the actual states and allowed transitions. Include retries, cancellation, or restart when relevant. Name the rules that must hold. Use a small state model and a checker if available. Show a readable diagram and the shortest known sequence for each violation. Say which rules you checked and any bounds.
