# Read-only Google Tasks inventory

Use when the user asks what is currently on their to-do list.

## Safe retrieval

1. Read from the intended account only (`personal` unless the user says otherwise).
2. List task lists, then list tasks with completed and hidden records included if the client requires it for a complete enumeration.
3. Exclude records with `status: completed` and `deleted: true` from the delivered inventory.
4. Group remaining tasks by task-list title. Within each list sort: overdue, due today, future-dated, undated.
5. Report date-only task due dates as dates; state the timezone/date basis used for the due-status classification. Google Tasks due values are commonly UTC timestamps even when the user operates in a local timezone.
6. Keep notes private unless needed to disambiguate an otherwise identical task.

## Evidence and safety

- State that the output was a live read and name the account queried.
- Include item counts by list and total active items.
- Never create, update, complete, delete, move, or otherwise mutate tasks during an inventory request.
- If authorization fails, report that fact rather than falling back to stale memory.

## User-facing shape

Present concise headings per task list, grouping overdue and due-today tasks before the remainder. Avoid task IDs unless the user asks for them or a later mutation needs unambiguous selection.
