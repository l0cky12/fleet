# Surgical Google Tasks deletion (approved-title set, full audit)

Pattern for deleting a *specific approved set* of tasks out of a Google Tasks
list while leaving everything else untouched. Use when the user has pre-approved
exactly which tasks to remove (destructive + listed as noise/duplicates) and
explicitly wants the KEEP set preserved.

Applies to any list, but "My Tasks" (the `isDefault` list) is the common target.
Use the personal token for lines tied to Liam's personal account
(`~/.hermes/google_token_personal.json`, has `tasks` scope).

## The pagination gotcha (read this first)

`tasks().list()` **caps `maxResults` at 100**. Passing `maxResults=1000` does NOT
error — it silently returns only the first 100 tasks. If you skip the pageToken
loop you will see only a truncated page and may conclude a task "doesn't exist"
(missing a duplicate on a later page) or miss a duplicate you were told to
delete. **Always paginate**:

```python
all_tasks = []
page_token = None
while True:
    resp = service.tasks().list(
        tasklist=LIST_ID, showCompleted=True, showHidden=True,
        maxResults=100, pageToken=page_token).execute()
    all_tasks.extend(resp.get('items', []))
    page_token = resp.get('nextPageToken')
    if not page_token:
        break
```

`showCompleted=True, showHidden=True` so a near-identical completed task can't
be confused with, or hide, an active one. `nextPageToken` is the only reliable
"are there more" signal.

## Workflow (two-phase: scan, then delete)

1. **Find the default list.** `tasklists().list()`; prefer the item with
   `isDefault==True`, else fall back to title `"My Tasks"`. Note: `isDefault` is
   often `None` in the payload even for the real default list, so the
   title-fallback is necessary.
2. **Scan phase (read-only).** Paginate ALL tasks. Match titles against the
   approved DELETE set using exact string equality. Print every match with its
   `id`. Assert each approved title actually has a match (count ≥ 1) and that no
   KEEP title overlaps the DELETE set. Payment/quote titles may have subtle
   differences in quotes that survive as exact duplicates — match on the exact
   literal.
3. **Confirm the delete set BEFORE mutating.** Hardcode the resolved task IDs
   (not titles) in the delete step. There is zero guessing at delete time —
   if a title in the wild differs from the approved title, stop and report
   rather than fuzzy-matching.
4. **Delete phase.** `service.tasks().delete(tasklist=LIST_ID, task=tid)`
   once per approved ID. Print each `DELETED id=... title=...`.
5. **Re-verify (fresh full pagination).** Print total count (should drop by the
   number deleted), assert 0 remaining tasks match the DELETE titles, and print
   every KEEP task (id + title + status) to prove it survived.

## Keep-list honesty

If the user's KEEP list names a task by a shortened label ("IT Printer Access")
but the live title is prefixed ("Re: IT Printer Access"), include BOTH the
exact live title(s) and the shorthand in the keep-set so the overlap check is
not fooled. Never delete a keep task just because its title looks similar to a
delete task.

## Example

```python
DELETE_IDS = {
    "<id1>": "Your Action1 confirmation code",
    "<id2>": 'Reminder to sign document "…"',
    "<id3>": 'Reminder to sign document "…"',   # exact duplicate
}
for tid, title in DELETE_IDS.items():
    service.tasks().delete(tasklist=LIST_ID, task=tid).execute()
    print(f"DELETED {tid}  {title!r}")
```

## Why verification matters

Google Tasks deletion is permanent (no trash/recycle). The before/after full
re-list with explicit "deleted-title count == 0" and "keep tasks all present"
is the only evidence that (a) you deleted exactly the approved set and (b) you
did not touch anything else. Report both counts, not just "done".
