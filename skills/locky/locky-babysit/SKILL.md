---
name: locky-babysit
description: "Follow a pull request until its checks and reviews settle."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/babysit (MIT), © 2026 Michael Denyer. -->

Check the current revision, required checks, open reviews, and merge conflicts. Use the runtime's PR watcher where available. On a wake, handle verified failures, straightforward feedback, or in-scope conflicts. For conflicts, read the installed `locky-fix-merge-conflicts` skill. Check again after pushing.

Call it ready when required checks pass on the current revision, review requirements are met, and it merges cleanly. Stop after two failed fixes to the same problem or when a decision requires the owner. Report current status and link the PR. Merge only with authorization.
