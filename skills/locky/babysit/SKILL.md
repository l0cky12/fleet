---
name: babysit
description: "Follow a pull request until its checks and reviews settle."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/babysit (MIT), © 2026 Michael Denyer. -->

Check the current revision, required checks, open reviews, and merge conflicts. In T3 Code, call `watch_pull_request` and end the turn. Elsewhere run `gh pr checks <number> --watch`. On a wake, work in this order: conflicts, review threads, CI. For conflicts, read the installed `fix-merge-conflicts` skill, and ask before a rebase or force-push on a shared branch. Fix verified failures and straightforward feedback. Judge bot comments on their merits. Check again after pushing.

Never call it done while a check is pending or failing. When required checks pass on the current revision, review requirements are met, and it merges cleanly, report the PR link and call `unwatch_pull_request`. Stop after two failed fixes to the same problem or when a decision requires the owner. Merge only with authorization.
