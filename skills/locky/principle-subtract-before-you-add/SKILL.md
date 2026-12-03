---
name: principle-subtract-before-you-add
description: "Remove confirmed dead work before adding a new path."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/principle-subtract-before-you-add (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Find unused or redundant code, settings, or steps in the affected flow. Confirm that nothing still depends on them, especially on live machines or shared settings. Remove them and check the simpler base, then add what the task requires. Cut before you polish. Design for what is actually used, not for edge cases nobody has hit, and skip checks the requirement does not ask for. If a file or section has nothing new in it, delete it instead of leaving a stub.
