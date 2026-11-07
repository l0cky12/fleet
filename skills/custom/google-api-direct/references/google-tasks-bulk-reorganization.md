# Google Tasks — Bulk Reorganization (e.g. Eisenhower quadrant restructure)

Validated pattern for restructuring an entire Google Tasks account (e.g.
reclassifying all tasks into Eisenhower quadrant lists). Sequence, quota
handling, and the 'My Tasks' limitation are all battle-tested.

## When to use
- User asks to reorganize ALL tasks into a new list structure (quadrants,
  categories, buckets), distributing an inbox/catch-all like 'My Tasks'.
- Any operation that moves a few hundred tasks and then wants to delete the
  emptied source lists.

## Proven sequence

1. **Read-only inventory first.** Enumerate `tasklists()`, then per list pull
   ALL tasks with `showCompleted=True, showHidden=True, maxResults=100` and
   paginate on `nextPageToken` (default caps at 100 — see main reference).
   Note title, `status`, `due`, `notes`, `parent`, `id`. Filter out
   `deleted=True`. This is your evidence and your planning input.

2. **Create the new lists** with exact titles. Read back and record their ids
   (look up by title at runtime rather than hardcoding ids).

3. **Classify every task** into a target list:
   - ACTIVE tasks: judge each individually (explicit id→target map is most
     defensible). Use a decision framework (e.g. Eisenhower) and prefer
     "urgent/overdue → Important+Urgent" when genuinely ambiguous.
   - COMPLETED tasks: they carry no operational weight, but if the directive
     is "no task lost," classify them too (keyword heuristic is fine, or map
     by semantic source list). They become archival history under a quadrant.

4. **Move** via `tasks().move(tasklist=src, task=id, destinationTasklist=tgt)`
   — never copy+delete (see main reference). **Throttle + retry + idempotent:**
   - ~0.1–0.2s sleep between calls.
   - Wrap each move: on `HttpError` 403 with "quota" in the message, sleep
     with backoff (5s×(attempt+1), cap ~60s) and retry; accept N retries.
   - Re-derive the plan from CURRENT state so a quota-interrupted run can
     simply be re-run to finish the remainder (do NOT double-move: building
     the plan only from tasks still in source lists makes it safe to resume).
   - Confirmed: rate-limited hard at ~130 rapid moves in one unthrottled burst.

5. **Verify before deleting.** Re-enumerate each source list (full, incl.
   completed+hidden); every one must have 0 tasks left. Only then delete.

6. **Delete the emptied source lists** `tasklists().delete(tasklist=id)`.

## Pitfalls hit in practice
- **'My Tasks' (the default list) can't be deleted** — permanent `400 Invalid
  Value`. Accept it: empty it and leave the empty shell. Do not loop forever.
- **Deleting a list destroys its completed/hidden tasks.** Relocate completed
  tasks BEFORE deletion if preservation is required.
- **Verify old lists are truly empty before deleting** — the safety check that
  prevents destroying a straggler task.
- **No batch endpoint**: one HTTP call per task. 300 tasks = 300 moves; budget
  runtime (with throttling + a few quota backoffs this is ~minutes).

## Verifying the result
Re-list tasklists; confirm only the intended new lists remain (plus the
undeletable 'My Tasks' shell if present). For each new list, count
active/completed and confirm total equals the pre-move total (nothing lost).
