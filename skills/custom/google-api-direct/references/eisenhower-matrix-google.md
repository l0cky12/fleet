# Eisenhower Matrix for Google Calendar & Tasks

Set up a 4-quadrant Eisenhower Matrix using Google Calendar color-coded calendars and Google Tasks lists.

## Concept

- **🔴 Do First** — Urgent & Important (crises, deadlines)
- **🟢 Schedule** — Not Urgent & Important (planning, strategy, skill-building)
- **🟡 Delegate** — Urgent & Not Important (interruptions, some meetings)
- **⬜ Eliminate** — Not Urgent & Not Important (time-wasters, busywork)

## Calendar setup (Google Calendar API)

> ⚠️ **Critical:** `colorId` values below use the **calendar palette** (IDs 1–24), NOT the event palette (IDs 1–11). These are different — using event IDs on a calendar gives you the wrong color. See `references/google-calendar-colors.md` for the full palette mapping.

Create 4 secondary calendars with distinct colors:

```python
from googleapiclient.discovery import build
service = build('calendar', 'v3', credentials=creds)

quadrants = [
    {"summary": "🔴 Urgent & Important (Do First)", "colorId": "3", "backgroundColor": "#f83a22", "foregroundColor": "#ffffff"},
    {"summary": "🟡 Urgent & Not Important (Delegate)", "colorId": "12", "backgroundColor": "#fad165", "foregroundColor": "#000000"},
    {"summary": "🟢 Not Urgent & Important (Schedule)", "colorId": "9", "backgroundColor": "#7bd148", "foregroundColor": "#ffffff"},
    {"summary": "⬜ Not Urgent & Not Important (Eliminate)", "colorId": "19", "backgroundColor": "#c2c2c2", "foregroundColor": "#ffffff"},
]
for q in quadrants:
    service.calendars().insert(body=q).execute()
```

### Moving an event to a different calendar

Events can't be "moved" directly. Pattern: get → copy → insert into target → delete from source.

```python
event = service.events().get(calendarId=source_id, eventId=event_id).execute()
# Strip auto-generated fields so it's treated as new
for field in ['id','colorId','iCalUID','etag','sequence','htmlLink','created','updated','creator','organizer']:
    event.pop(field, None)
service.events().insert(calendarId=target_id, body=event).execute()
service.events().delete(calendarId=source_id, eventId=event_id).execute()
```

### Listing all calendars

```python
cals = {c['summary']: c for c in service.calendarList().list().execute().get('items', [])}
```

## Tasks setup (Google Tasks API)

Create 4 task lists:

```python
service = build('tasks', 'v1', credentials=creds)
for name in ["🔴 Do First", "🟡 Delegate", "🟢 Schedule", "⬜ Eliminate"]:
    service.tasklists().insert(body={"title": name}).execute()
```

### Moving a task between lists

```python
# PREFERRED — use the move endpoint (reliable, no duplication)
service.tasks().move(
    tasklist=source_id,
    task=task_id,
    destinationTasklist=target_id
).execute()

# DO NOT use get → insert → delete (copy+delete). The original task
# respawns with a new ID after deletion, leaving a duplicate in the
# source list AND the copy in the target. This also breaks recurring
# tasks which keep generating new instances in both lists.
```

### Recurring task caveat

Tasks with a daily/weekly repeat pattern in Google Tasks will auto-generate new
instances even after being moved to another list. The API cannot disable
recurrence — this must be done through the Google Tasks UI. When classifying
from My Tasks, check for recurring tasks and handle them separately.

### Required scopes

- Calendar: on work token (`https://www.googleapis.com/auth/calendar`)
- Tasks: on personal token (`https://www.googleapis.com/auth/tasks` — NOT in default work scope set)

### Work account restriction

The work Google account (ldecareaux@nomma.net) is **read-only for calendar — full stop**. Never create, modify, or delete ANY calendar resource on that account, even with explicit user approval. This includes:
- Events (obviously)
- Calendars themselves (colored bucket structure, quadrant calendars, etc.)
- Calendar settings or colors

All calendar writes (events AND calendar creation) go to the personal account (vernondustin047@gmail.com) only. Calendar reads can search both accounts.

## Workflow

1. **My Tasks** stays as inbox — dump everything there first
2. **Show plan before executing** — When reorganizing a user's calendar, present the complete plan first: list each event with its proposed target quadrant, and get explicit approval before moving anything. The user wants to see "which day it is, how much needs doing, then the right bucket."
3. **Classify each item into a quadrant** — Use the classification heuristics below. Check attendee names: events involving certain people may have fixed quadrant assignments.
4. **Batch classify, then batch move** — Present the day's events grouped by proposed quadrant. Move all events for a day in one operation once approved.
5. **Reduce redundant event density** — If multiple near-identical recurring blocks exist (e.g. 8 daily "Check Email - Tickets" events), suggest collapsing to a reasonable number (e.g. morning, midday, end-of-day). Get approval on count before deleting excess.
6. **Move to the corresponding colored calendar or named task list** — Use the `move()` endpoint (not copy+delete — see above).
7. **Review weekly** — reschedule drifters

## Classification heuristics

| Quadrant | Calendar color | Signals |
|----------|---------------|---------|
| 🔴 Do First | Red | ≤2 day deadline, time-slot blocked, "urgent"/"ASAP", health/safety |
| 🟢 Schedule | Green | Strategic project, policy, skill-building, learning, **household maintenance/chores**, no immediate deadline |
| 🟡 Delegate | Yellow | Operational task someone else could do, equipment swap, routine requests |
| ⬜ Eliminate | Gray | Duplicates, "someday/maybe", chores-as-tasks, overdue with no impact |