---
name: locky-thermo-nuclear-review
description: "Review a branch for correctness, breakage, and defensive security issues."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/thermo-nuclear-review (MIT), © 2026 Cursor and Michael Denyer. -->

Review issues introduced by the diff. Trace changed behavior through callers and tests. Check validation, permissions, privacy, and recovery after failures. Check config names, secret locations, ports, compatibility, and whether disabled features stay disabled.

Use safe checks and report findings with evidence, realistic severity, user impact, a file location, and a concrete fix. Label unresolved questions as gaps. Read review-bot claims after your own pass and check them against the diff.
