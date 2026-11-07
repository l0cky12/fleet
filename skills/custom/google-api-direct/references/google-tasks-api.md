# Google Tasks API — Direct Query Reference

API name: `"tasks"`, version: `"v1"`

## Task lists

```
GET  https://tasks.googleapis.com/tasks/v1/users/@me/lists
POST https://tasks.googleapis.com/tasks/v1/users/@me/lists  {"title": "..."}
```

Python:
```python
service = build("tasks", "v1", credentials=creds)

# List all task lists
tasklists = service.tasklists().list().execute()
for tl in tasklists.get("items", []):
    print(f"[{tl['id']}] {tl['title']}")

# Create a task list
new = service.tasklists().insert(body={"title": "Shopping"}).execute()
```

## Tasks within a list

```
GET  https://tasks.googleapis.com/tasks/v1/lists/{listId}/tasks
POST https://tasks.googleapis.com/tasks/v1/lists/{listId}/tasks
```

### List active tasks (incomplete)

```python
tasks = service.tasks().list(
    tasklist=list_id,
    showCompleted=False,   # omit completed items
    showHidden=False,      # exclude hidden items
    maxResults=100,
).execute()
```

### Move a task between lists (reorder within a list, or between lists)

```python
# Reorder within same list
service.tasks().move(
    tasklist=list_id,
    task=task_id,
    parent=prev_task_id  # omit to move to top
).execute()

# Move to a different task list (PREFERRED — reliable)
moved = service.tasks().move(
    tasklist=source_list_id,
    task=task_id,
    destinationTasklist=target_list_id
).execute()
print(f"Moved to new list, new id: {moved['id']}")
```

### Get a single task

```python
t = service.tasks().get(tasklist=list_id, task=task_id).execute()
```

### Create a task

```python
body = {
    "title": "Buy milk",
    "notes": "2% organic, gallon",
    "due": "2026-07-24T00:00:00.000Z",   # ISO 8601 with Z suffix
}
t = service.tasks().insert(tasklist=list_id, body=body).execute()
print(f"Created: {t['id']}")
```

### Update a task (title, notes, due date)

```python
t = service.tasks().get(tasklist=list_id, task=task_id).execute()
t["title"] = "Buy oat milk"
t["notes"] = "revised preference"
service.tasks().update(tasklist=list_id, task=task_id, body=t).execute()
```

### Mark a task complete

```python
t = service.tasks().get(tasklist=list_id, task=task_id).execute()
t["status"] = "completed"
service.tasks().update(tasklist=list_id, task=task_id, body=t).execute()
```

### Delete a task

```python
service.tasks().delete(tasklist=list_id, task=task_id).execute()
```

### Clear all completed tasks from a list

```python
service.tasks().clear(tasklist=list_id).execute()
```

## Task data model

```json
{
  "id": "string",
  "title": "string",
  "notes": "string",
  "status": "needsAction" | "completed",
  "due": "2026-07-24T00:00:00.000Z",
  "completed": "2026-07-24T15:30:00.000Z",
  "deleted": false,
  "links": [],
  "position": "string",         // top-level ordering key
  "parent": "string",           // for subtasks
  "etag": "string"
}
```

## Pitfalls

- **Due date format** — Google Tasks requires full ISO 8601 datetime with `Z`
  suffix (`"2026-07-24T00:00:00.000Z"`). Passing `"2026-07-24"` alone will
  be rejected or silently converted to a timezone-aware timestamp.
- **No batch operations** — The Tasks v1 API does not support batch endpoints.
  Loop over individual calls for multiple creates/updates/deletes.
- **Hidden tasks** — `showHidden=False` is the default. Tasks hidden via the
  Google Tasks UI won't appear unless you pass `showHidden=True`.
- **Position sorting** — Tasks have a `position` opaque string that controls
  ordering. Use `move` endpoint to reorder: `service.tasks().move(tasklist=id, task=id, parent=prev_id).execute()`.
- **Rate limits — bulk MOVE hits a hard per-user quota fast.** The published
  "100,000 writes / 100s" is NOT what you'll see in practice. Rapid-fire
  `move()` calls trip `403 {"reason":"quotaExceeded"}` after only ~100–150
  calls in a tight loop. For any bulk operation (reorganizing, moving a few
  hundred tasks): throttle (~0.1–0.2s sleep between calls), and wrap every
  call in a retry that sleeps (backoff, e.g. 5s×(attempt+1), cap ~60s) then
  retries on `HttpError` 403 with "quota" in the message. Also make the move
  pass **idempotent** — re-derive the plan from the CURRENT account state
  (enumerate what's still in the source lists, `showCompleted=True,
  showHidden=True`, paginate) rather than trusting a cached plan, so you can
  simply re-run the script to resume after a quota interruption. See
  `references/google-tasks-bulk-reorganization.md`.
- **The default 'My Tasks' list CANNOT be deleted via the API** — every
  `tasklists().delete()` on it returns `400 "Invalid Value"`. Google reserves
  it as the account's permanent default bucket, so it can never be removed
  (in most accounts it isn't removable in the UI either). To "delete" it you
  must instead move every task out until it is empty (0 tasks), then leave
  the empty shell in place and report that only the API-present lists were
  actually deleted. Don't treat the residual empty 'My Tasks' as a failure —
  the substantive goal is emptying it.

  Related: deleting a task list **destroys its completed AND hidden tasks with
  it**. If the directive is "no task may be lost," relocate completed/hidden
  tasks into their target lists (or a semantic-match list) BEFORE deleting the
  source lists — otherwise their history is permanently gone.
- **Move between lists (not copy+delete)** — Always use `move(tasklist=src, task=id, destinationTasklist=tgt)`
  to move a task to a different list. The `get()` → `insert()` → `delete()` pattern (copy+delete) does NOT
  work reliably — the original task respawns with a new ID after deletion, leaving a duplicate in the
  source list and the copy in the target. This also breaks recurring tasks, which keep generating new
  instances.
- **Recurring tasks auto-generate** — When a recurring task (daily/weekly repeat) is moved or deleted,
  Google Tasks may auto-create the next instance in the original list. The only way to stop recurring
  tasks is through the Google Tasks UI — the API cannot disable recurrence. Moving a recurring task to
  another list brings the pattern with it, and it may continue generating new instances in both lists.