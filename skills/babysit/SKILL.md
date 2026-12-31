---
name: babysit
description: Use when asked to shepherd an open PR through checks and review.
---

1. Check the current head, base, dependencies, conflicts, failed checks and unresolved feedback.
2. Within authorization, fix conflicts and root causes, then handle clear comments. Defer product decisions. Verify and push fixes together.
3. In T3 the parent calls `watch_pull_request` and ends the turn when waiting. Recheck the head on events. Never poll. Without events, report the last verified state.
4. Stop when ready, closed, blocked or after three unsuccessful rounds. Unwatch before handoff. List fixes, remaining comments and checks. Preserve approval gates. Merge only when authorized.
