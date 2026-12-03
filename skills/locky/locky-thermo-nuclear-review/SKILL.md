---
name: locky-thermo-nuclear-review
description: "Review a branch for correctness, breakage, and defensive security issues."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/thermo-nuclear-review (MIT), © 2026 Cursor and Michael Denyer. -->

Check changed behavior, validation, permissions, privacy, settings, and failure paths within the authorized scope. Read callers and relevant tests. Use safe checks to verify findings where possible. Give severity, file, user impact, and a concrete fix. Call out important gaps and keep product edits separate from the review.
