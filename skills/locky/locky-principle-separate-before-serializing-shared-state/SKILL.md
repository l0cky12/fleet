---
name: locky-principle-separate-before-serializing-shared-state
description: "Keep concurrent jobs from overwriting each other."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/principle-separate-before-serializing-shared-state (MIT), © 2026 Lauren Tan and Michael Denyer. -->

List the files, branches, or records that could receive two writes. Give each job its own output or key where possible. If there must be one shared writer, define who it is and how others hand results to it. Check simultaneous or retried work.
