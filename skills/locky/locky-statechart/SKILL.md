---
name: locky-statechart
description: "Draw the states a process moves through and check which rules can fail."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/statechart (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Trace the actual states and allowed transitions, including retries, cancellation, or restart when relevant. Name the rules that must hold. Run a checker on a small state model if available. Show a readable diagram and the shortest known sequence for each violation. State the checked rules and bounds. If no checker ran, label the diagram unchecked.
