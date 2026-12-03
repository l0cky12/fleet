---
name: locky-principle-guard-the-context-window
description: "Keep long logs and repeated reads from filling the session."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/principle-guard-the-context-window (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Search first, then read only the lines around useful hits. Summarize evidence with a source and keep a small checkpoint for long work. Use a separate helper only if explicitly authorized and the task cannot be bounded as cheaply in the current session. Return compact results.
