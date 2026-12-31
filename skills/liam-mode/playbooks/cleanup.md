# Worktree and disk cleanup

This deletes user state with no code review, so the gates are the review.

1. Record free space. List worktrees from `git worktree list`, never hand-typed paths. Classify each by size, age, merge state, uncommitted work, PR state and the newest thread touching it.
2. Any suggested bucket is advice, not permission. Get the owner's pinned and active threads and cross-check every candidate. Pinned wins. Check transcripts for threads that spawn helper worktrees.
3. Hold for a decision whenever a worktree has tracked edits, untracked files, hidden or skip-worktree edits, autostash entries, ignored files such as `.env`, commits only the reflog reaches, a lock, or active use. Show the status and diff first. An empty diff never means no work, since diffs omit untracked files.
4. Clean, merged and idle trees may proceed. Remove each with `git worktree remove`, never `rm -rf` around a lock, then `git worktree prune`. Preserve unreachable commits with a branch first.
5. Clear only caches the owner has not asked to keep. Confirm free space again.

Report space before and after, trees removed and a reason for each held back.
