---
name: principle-redesign-from-first-principles
description: "Fit a new requirement into a coherent design."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/principle-redesign-from-first-principles (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Read all affected files first. Write the old and new jobs as if planning them together today, and ask what you would build if the new requirement had been there from the start. Find the smallest shape that supports both. Keep compatibility people depend on, and replace repeated workarounds where scope permits. Carry the change through every reference, including types, docs, and examples. Plan the whole redesign, then deliver it in small steps. If it grows past a small change, stop and redo the size check before coding. Verify old and new behavior.
