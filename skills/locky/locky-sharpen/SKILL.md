---
name: locky-sharpen
description: "Rewrite a vague request into a task an agent can complete."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/sharpen (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Find the part of the request where guessing could change the answer. Read the available context and resolve what you can. Rewrite the brief with its goal, scope, limits, and one visible done condition. Surface only decisions that the owner still needs to make.
