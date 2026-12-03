---
name: locky-babysit
description: "Follow a pull request until its checks and reviews settle."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/babysit (MIT), © 2026 Michael Denyer. -->

Read the current branch, checks, and unresolved comments. Use the runtime's PR watcher where available. On a wake, fix verified failures and straightforward review findings within scope, then push and check the new revision. Stop when ready, after two failed fixes to the same problem, or when an owner decision is required. Report the PR link and current status. Merge only with authorization.
