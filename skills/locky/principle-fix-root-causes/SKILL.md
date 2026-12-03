---
name: principle-fix-root-causes
description: "Fix the first thing that goes wrong."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/principle-fix-root-causes (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Reproduce the failure first, then follow the failing action back through the real logs, code, or settings. Find the earliest incorrect state and prove it explains the symptom. Fix it there and rerun the original check. Look for other places with the same fault and fix them too. If the state should never happen, a guard, retry, or swallowed error only hides the bug. Keep a guard when the state is a legitimate possibility.
