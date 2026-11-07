# Conversational Task Lifecycle

When the user says `"also add X"`, `"mark Y done"`, or `"I already did Z"` **mid-conversation**, handle Google Tasks CRUD proactively — don't ask clarifying questions for obvious cases.

## Signal Detection

Phrases that indicate a task management action:

| User says | Action |
|---|---|
| `"also add <task>"` | Create new task |
| `"also I need to <task>"` | Create new task |
| `"mark <task> done"` / `"complete <task>"` | Mark task completed |
| `"I already did <task>"` / `"already emailed"` | Mark named task completed |
| `"also <refinement> too"` / OOB update with more detail | Update existing task (merge, don't duplicate) |

## Task Creation Pattern

```python
from datetime import datetime, timedelta, timezone

task = {
    "title": "<clear, actionable title from user's words>",
    "notes": "<context extracted from conversation — who, what, where>",
    "due": (datetime.now(timezone.utc) + timedelta(days=1)).strftime("%Y-%m-%dT00:00:00Z")
}
service.tasks().insert(tasklist=my_tasks_id, body=task).execute()
```

### Defaults

- **Due date**: next calendar day by default. If user says "today" or context implies urgency, set to today.
- **Title**: Use the user's exact words, cleaned up for typos and expanded abbreviations (CB → Chromebooks, JROTC → JROTC, etc.)
- **Notes**: Add conversational context — what was discussed, why it matters, relevant details from the conversation.

## Refinement Handling

When the user adds more detail in a follow-up or OOB message:

1. **Search for the existing task** by fuzzy title match in the active task list
2. **Merge the new info** — update notes and/or due date, don't create a duplicate
3. Use `service.tasks().patch(tasklist=my_tasks_id, task=tid, body=body).execute()`

```python
# Merge refinements into existing task
body = {
    "title": "<updated title if needed>",
    "notes": "<existing notes + new details>",
    "due": "<updated due date if needed>"
}
service.tasks().patch(tasklist=my_tasks_id, task=tid, body=body).execute()
```

## Task Completion Pattern

When user says they already did something:

1. Fetch active tasks
2. Fuzzy-match title (case-insensitive, substring)
3. Set `status: "completed"` via patch

```python
body = {"status": "completed"}
service.tasks().patch(tasklist=my_tasks_id, task=tid, body=body).execute()
```

## Pitfalls

- **Don't create duplicates** — always search active tasks first before adding
- **Discover task lists first** — Users with Eisenhower Matrix setups (🔴 Do First, 🟢 Schedule, 🟡 Delegate, ⬜ Eliminate) won't have tasks in `My Tasks`. Call `service.tasklists().list().execute()` and scan for emoji-prefixed quadrant lists. Default to `My Tasks` only when no quadrant lists exist.
- **Don't ask "what due date?"** — infer from context (today/next day/urgency) with reasonable defaults
- **Typo-friendly** — the user types fast with shorthand and typos (e.g. "phising", "absences", "jrotc"). Interpret generously.
- **OOB message refinements** — a subsequent out-of-band message with more detail is an UPDATE to the task just created, not a new task.
- **Domain context vs task title** — A user may say "I did flashcards AND labs FOR THE CCNA" but the task title is just "Flashcard" (no "CCNA" in the title). The domain qualifier ("for the CCNA") is in the user's description, not the task. Match on task-specific keywords first ("flashcard"), then verify the task is in the expected quadrant list for that domain (🟢 Schedule for skill-building). Don't require every keyword from the user's description to appear in the task title.