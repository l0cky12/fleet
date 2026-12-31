---
name: pr-watch
description: Use when asked to watch a PR or when the requested action depends on checks or reviews.
---

# Watch a PR

## When to use

Watch when asked or when the task requires checks or reviews. Opening a PR alone doesn't start a watch.

## Steps

1. **Check** the latest commit, conflicts, CI and reviews.
2. **Triage** conflicts first, then failing checks, then comments. Read failing lines with `ci_logs`. Expand as needed.
3. **Fix** only when authorized. Batch related fixes, verify together and push before waiting.
4. **Wait** in the parent T3 thread. Call `watch_pull_request`, end the turn and recheck the latest commit on each event. Never poll.
5. **Stop** when ready, closed, merged or blocked. Call `unwatch_pull_request` for active watches. Report the commit, fixes, checks and outstanding reviews.

## Hard rules

Watching alone authorizes no edits or merges. Preserve approvals. If events fail, report the last verified state.
