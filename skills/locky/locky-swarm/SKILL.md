---
name: locky-swarm
description: "Split a large task into independent slices and combine the results."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/swarm (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Name the slices, the check each must satisfy, and how you will combine them. Use one session to cover the slices by default. When the owner explicitly asks for simultaneous helpers, use the requested count or two by default, read the [model sheet](../locky-setup-locky/references/models.md) and the owner's override, and give each helper a distinct scope and output path. Verify their results and report any missing slice.
