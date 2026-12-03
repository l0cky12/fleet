---
name: principle-attack-the-premise
description: "Test the assumption behind fixes that keep failing."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/principle-attack-the-premise (MIT), © 2026 Lauren Tan and Michael Denyer. -->

After two fixes fail the same check, write the shared assumption in one sentence. Find the cheapest way to show it could be false, and look at how the failures are distributed, not only how large they are. Run that check before editing again. If the evidence contradicts the assumption, look for what the failures share. If one part always lands on the losing side, change what puts it there instead of adding a mechanism that cleans up after it. Use the observed result to change direction or name the remaining uncertainty.
