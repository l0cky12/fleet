---
name: locky-fix-ci
description: "Fix an automated pull request check that is failing."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/fix-ci (MIT), © 2026 Cursor and Michael Denyer. -->

Confirm which revision failed and read the failing step or linked logs. Identify the first meaningful error. Make the smallest scoped fix and rerun the same check locally where possible. Push to the work branch when authorized and confirm the remote result for the new revision. Report what is still pending.
