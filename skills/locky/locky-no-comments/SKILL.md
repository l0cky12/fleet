---
name: locky-no-comments
description: "Remove comments that repeat the code and keep the reasons people need."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/no-comments (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Read the requested comments and the logic they describe. On an authorized copy or diff, remove comments that repeat obvious code. Keep source links, legal notices, and explanations of external constraints. If a safety rule lives only in a comment, name the cheapest check that could enforce it. Report what changed and why any doubtful comment stayed.
