# Task + Calendar Parallel Scheduling

A recurring user pattern: they ask to schedule something by **both** adding a Google
Tasks entry **and** time-blocking it on a calendar. The task serves as the tracker
(visible in lists, searchable), the calendar event as the dedicated time slot.

## When to use this

The user says things like:
- "Put it on my task list and time block it for tomorrow at 10am"
- "Add a task and block the time"
- "Schedule deployment for Thursday morning — task and calendar"

This is distinct from just creating a task (no time block) or just a calendar event
(no task tracking). Both are needed.

## Workflow

### 1. Identify the target calendar

The user organizes events into Eisenhower Matrix calendars:

| Calendar | colorId | When to use |
|----------|---------|-------------|
| 🔴 Do First | `3` (red) | Urgent tasks involving specific people, onboarding, physical setup |
| 🟡 Delegate | `12` (yellow) | Things to hand off |
| 🟢 Schedule | `9` (green) | **Default for deployment/planned work** — important but not urgent |
| ⬜ Eliminate | `19` (gray) | Nice-to-know, no action |

**For deployment tasks** (deploying an app, running a script, installing something),
use 🟢 Schedule unless stated otherwise.

### 2. Create the Google Tasks entry

```python
body = {
    "title": "Deploy Phising Game on laptop",
    "notes": "Deploy via Docker from github.com/l0cky12/Phising-Game",
    "due": "2026-07-29T00:00:00.000Z",     # use tomorrow's date
}
task = svc_tasks.tasks().insert(
    tasklist="MDk0MTI5OTYwODAzNTU0MDQwNzc6MDow",  # "My Tasks" list ID
    body=body
).execute()
```

**Important:** Use the user's primary "My Tasks" list (ID: `MDk0MTI5OTYwODAzNTU0MDQwNzc6MDow`)
for personal scheduling tasks. The user also maintains quadrant-specific task lists
(🔴 Do First, 🟡 Delegate, 🟢 Schedule, ⬜ Eliminate) — default to "My Tasks" unless
the request clearly belongs in a specific quadrant.

### 3. Create the calendar time block

```python
event = {
    "summary": "Deploy Phising Game on laptop",
    "description": "Deploy from github.com/l0cky12/Phising-Game",
    "start": {
        "dateTime": "2026-07-29T10:00:00",
        "timeZone": "America/Chicago",
    },
    "end": {
        "dateTime": "2026-07-29T11:00:00",
        "timeZone": "America/Chicago",
    },
}
cal_id = "01691797f4855c7c62e2ce2aa21a74c8b5afc2795f6257b9f66e1f910115a647@group.calendar.google.com"  # 🟢 Schedule
event = svc_cal.events().insert(calendarId=cal_id, body=event).execute()
```

**Duration defaults:** If the user doesn't specify an end time, default to **1 hour**
for deployment/setup tasks, **30 minutes** for simple tasks (check something, make a
call, respond to email).

### 4. Cross-reference (optional but useful)

For better context when reviewing either the task or the event later:

- In the **task notes**, mention the time block: "Time-blocked 10-11am on 🟢 Schedule"
- In the **event description**, mention the task: "See task in My Tasks"

This helps the user find the other half of the pair when reviewing one side.

## Complete example

```python
import json
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

TOKEN = "/home/liam/.hermes/google_token_personal.json"
with open(TOKEN) as f:
    td = json.load(f)
creds = Credentials.from_authorized_user_info(td, td.get("scopes", []))
if creds.expired and creds.refresh_token:
    creds.refresh(Request())
    with open(TOKEN, "w") as f:
        f.write(creds.to_json())

# Build both services
svc_tasks = build("tasks", "v1", credentials=creds)
svc_cal = build("calendar", "v3", credentials=creds)

# --- Create task ---
task_body = {
    "title": "Deploy Phising Game on laptop",
    "notes": "Deploy via Docker from github.com/l0cky12/Phising-Game. Time-blocked 10-11am on 🟢 Schedule.",
    "due": "2026-07-29T00:00:00.000Z",
}
task = svc_tasks.tasks().insert(
    tasklist="MDk0MTI5OTYwODAzNTU0MDQwNzc6MDow",
    body=task_body
).execute()

# --- Create calendar event ---
event_body = {
    "summary": "Deploy Phising Game on laptop",
    "description": "Deploy from github.com/l0cky12/Phising-Game. See task in My Tasks.",
    "start": {"dateTime": "2026-07-29T10:00:00", "timeZone": "America/Chicago"},
    "end":   {"dateTime": "2026-07-29T11:00:00", "timeZone": "America/Chicago"},
}
event = svc_cal.events().insert(
    calendarId="01691797f4855c7c62e2ce2aa21a74c8b5afc2795f6257b9f66e1f910115a647@group.calendar.google.com",
    body=event_body
).execute()

print(f"Task: {task['id']}")
print(f"Event: {event['id']}")
```

## Pitfalls

- **Don't create only one** — If the user asked for both, create both. Creating
  just a task or just an event misses half the request.
- **Don't invent a duration** — If no duration is specified, use 1 hour as a
  reasonable default for deployment tasks, 30 min for quick tasks.
- **Timezone matters** — The user is in **America/Chicago** (CDT until Nov 1, then CST).
  Always include `timeZone` in event start/end, or use explicit UTC offsets.
- **Tomorrow = date math** — When the user says "tomorrow," compute
  `datetime.now() + timedelta(days=1)` and format as YYYY-MM-DD.
- **Venv may need fallback** — The primary venv at
  `/home/liam/.hermes/venvs/google-workspace/` may have broken symlinks in
  some environments. Fallback: create a temp venv with
  `python3 -m venv /tmp/google-venv && /tmp/google-venv/bin/pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client`.
- **Token lifespan** — The personal token auto-refreshes if `refresh_token` is
  present. Always save the refreshed token back to disk.