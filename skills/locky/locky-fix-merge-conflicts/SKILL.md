---
name: locky-fix-merge-conflicts
description: "Reconcile conflicting branch edits and verify the combined result."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/fix-merge-conflicts (MIT), © 2026 Cursor and Michael Denyer. -->

Confirm the target branch and whether anyone else uses the work branch. Read both sides of each conflict and preserve their intended behavior. Check affected files and run relevant tests before finalizing. If both edits make incompatible product choices, give the owner the decision and impact. Get authorization before rewriting shared history.
