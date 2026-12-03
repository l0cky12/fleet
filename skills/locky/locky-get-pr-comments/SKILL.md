---
name: locky-get-pr-comments
description: "Turn open review comments into a short action list."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/get-pr-comments (MIT), © 2026 Cursor and Michael Denyer. -->

Read the open review threads for the current pull request. Group feedback that shares one cause. For each action, give the plain request, your disposition, and a direct link to each original comment. Flag decisions for the owner and show feedback already handled separately only when it affects the next action.
