---
name: locky-deslop
description: "Clean up noisy code edits while keeping behavior intact."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/deslop (MIT), © 2026 Cursor and Michael Denyer. -->

Read the changed lines and their callers. Remove unnecessary wrappers, dependencies, repetition, and obsolete guards that were added without a real need. Keep error handling and compatibility that users rely on. Run the smallest relevant check and explain any cleanup that you left for another change.
