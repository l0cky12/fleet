---
name: pr-watch
description: Use when asked to watch a PR or when the requested action depends on checks or reviews.
---

# Watch pull requests through T3 events

Opening a PR alone does not request monitoring. Link it and return unless
the task requires waiting. Keep monitoring in the parent T3 thread.

1. Confirm the repository, PR and current head. Push any requested fixes first.
2. If already closed, merged or ready, act on the current state within the
   user's authorization. Watching alone grants no permission to edit or merge.
3. When waiting in T3, call `watch_pull_request` and end the turn. Do this
   again whenever another wait is needed. Never poll, sleep or schedule checks.
   If events are unavailable, report the last verified state and the limitation.
4. On notification, recheck the current head and discard stale results. Group
   failures with the same cause. Use `ci_logs` for the first relevant failure
   and expand only as needed. Rerun only authorized, plausibly transient jobs.
5. Preserve approvals and merge protections. Before handing back, call
   `unwatch_pull_request` for any active watch. Report head, checks, reviews
   and any blocker. Never claim a merge without confirmation.

For local verification, combine dependent commands with failure propagation.
Wait for completion or use a blocking wait with a realistic timeout. Keep full
logs private and return a summary plus failing lines. Expand truncated evidence
before diagnosing. Honor requests for complete output.
