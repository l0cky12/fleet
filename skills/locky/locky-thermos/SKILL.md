---
name: locky-thermos
description: "Review a change for breakage and maintenance cost in one session."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/thermos (MIT), © 2026 Cursor and Michael Denyer. -->

Read the diff and related callers once. Apply the checklists from the installed `locky-thermo-nuclear-review` and `locky-thermo-nuclear-code-quality-review` skills in the same session.

Reuse evidence across both passes. Combine findings by cause and rank them by user impact. Cite evidence and the smallest fix. Report checks run and remaining gaps.
