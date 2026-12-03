---
name: locky-thermo-nuclear-code-quality-review
description: "Find changes that make a repo harder to maintain."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/thermo-nuclear-code-quality-review (MIT), © 2026 Cursor and Michael Denyer. -->

Read the diff and follow the connected callers and settings. Check for duplicate paths, confusing ownership, hidden state, and abstractions that add work. Report the few issues with concrete maintenance costs, file links, and the simplest correction. Keep preferences out of the findings unless they cause a demonstrated problem.
