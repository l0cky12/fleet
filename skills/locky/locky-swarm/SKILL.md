---
name: locky-swarm
description: "Split a large task into independent slices and combine the results."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/swarm (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Name the slices, the check each must satisfy, and how you will combine them. Use one session by default. For a comparison, give each candidate the same brief and score it by the same checks.

If the owner asks for simultaneous helpers, use the requested count or two. Read the model sheet in the installed `locky-setup-locky` skill and the owner's override. Give each helper a distinct output path. Verify their results and report any missing slice.
