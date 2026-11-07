# Targeted Google Tasks completion

## Selection

1. Enumerate every task list.
2. List tasks with `showCompleted=True` and `showHidden=True` while filtering candidates to `status == "needsAction"`.
3. Match the exact stored title and canonical due date (`YYYY-MM-DDT00:00:00.000Z`). Establish “today” from live system/API context; do not infer it from conversation timestamps.
4. Preserve duplicates with other due dates or lists; record why they were excluded.

### Parenthetical in the request is ticket metadata, not title content

When the completion request describes a task with parenthetical context — e.g. `"Printer (Teri Keller, school nurse)"`, `"CADET ORIENTATION PRESENTERS (Col Kline, ~240 cadets tomorrow)"`, `"Re: IT Printer Access (Kaimsha Anderson — still can't print)"` — the parenthetical is usually **ticket-derived metadata, not part of the stored title**. The actual stored titles are the short versions: `Printer`, `CADET ORIENTATION PRESENTERS`, `Re: IT Printer Access`. These email-ticket-derived tasks (auto-created via a Gmail→Tasks bridge) keep only the ticket subject line as the title.

Match by the **base title** (strip the parenthetical), enumerate the live list first, and confirm the match resolves to exactly one unambiguous `needsAction` task. Do not require the full parenthetical string to match or you will wrongly conclude "task not found". Report the resolved stored title in the summary.

## Safe update

Fetch each selected task first. Build an update body containing `id`, `title`, `status: "completed"`, and existing `notes`, `due`, `parent`, and `position` fields when present. Call:

```python
service.tasks().update(tasklist=list_id, task=task_id, body=body).execute()
```

Including `id` in the body is important: omitting it can return `400 Missing task ID` even when the task path parameter is correct.

## Verification

Read back each task with `service.tasks().get(tasklist=list_id, task=task_id).execute()`. Confirm exact task ID, title, due date, and `status: "completed"`; retain the raw update and read-back JSON for evidence. Do not make calendar calls for a Tasks-only request.
