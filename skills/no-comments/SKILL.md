---
name: no-comments
description: "Remove comments that repeat the code and keep the reasons people need."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/no-comments (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Read the requested comments and the logic they describe. On an authorized copy or diff, cut comments that repeat what the code does. Keep explanations of why a choice was made, even when a reader could infer the reason elsewhere. When both appear in one block, shorten it and keep the reason next to the code. Compare the result with the original before saving.

Keep source links, legal notices, and external constraints. If a safety rule lives only in a comment, name the cheapest check that could enforce it. Report what changed and why any doubtful comment stayed.
