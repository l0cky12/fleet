# Google Tasks — Idea/Feature Capture

Use when the user says "add to my task list" or asks to save an idea for later.

## Prerequisites

- Python venv at `/home/liam/.hermes/venvs/google-workspace/bin/python3`
- OAuth token at `~/.hermes/google_token_personal.json` (personal account)
- The `google-api-direct` skill for full reference

## Standard Capture Pattern

Write a Python script to `/tmp/` and run it with the google-workspace venv.

### Script template

```python
import json, os
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

ACCOUNT = "personal"
TOKEN_PATH = f"/home/liam/.hermes/google_token_{ACCOUNT}.json"

with open(TOKEN_PATH) as f:
    token_data = json.load(f)

creds = Credentials.from_authorized_user_info(
    token_data, token_data.get("scopes", [])
)

if creds.expired and creds.refresh_token:
    creds.refresh(Request())
    with open(TOKEN_PATH, "w") as f:
        f.write(creds.to_json())

service = build("tasks", "v1", credentials=creds)

# Find "My Tasks" list
tasklists = service.tasklists().list().execute()
my_tasks_id = None
for tl in tasklists.get("items", []):
    if tl["title"] == "My Tasks":
        my_tasks_id = tl["id"]
        break

if not my_tasks_id:
    print("Could not find 'My Tasks' list")
    exit(1)

# Create the task
body = {
    "title": "Action-oriented title here",
    "notes": "Detailed bullet points here",
}
t = service.tasks().insert(tasklist=my_tasks_id, body=body).execute()
print(f"✅ Task created: {t['id']}")
print(f"   Title: {t['title']}")
```

### Rules

- **Title**: starts with a verb ("Create", "Build", "Set up", "Investigate", "Research") — it's an action for future you
- **Notes**: structured bullet points, not prose. Include enough context that you won't need to re-explain
- **Due**: do NOT set a due date unless the user explicitly specifies one
- **Account**: always use `personal` account unless the user specifies `work`
- **List**: always "My Tasks" unless the user names a different list
- **Updating existing tasks**: use `tasks().list()` to find the task, then `tasks().update()` to modify notes/body only

## Update an existing task

```python
# Find the task
tasks = service.tasks().list(tasklist=my_tasks_id, showCompleted=False, ...).execute()
for t in tasks.get("items", []):
    if "<partial title>" in t["title"]:
        task_id = t["id"]
        break

# Update
t = service.tasks().get(tasklist=my_tasks_id, task=task_id).execute()
t["notes"] = "updated notes here"
service.tasks().update(tasklist=my_tasks_id, task=task_id, body=t).execute()
```

## Pitfalls

- Token path is absolute: `/home/liam/.hermes/` not `~/.hermes/` (tilde expansion differs inside Hermes profile sandbox)
- Always refresh expired tokens before building the service
- No batch operations — loop individual calls for multiple tasks
- Task `notes` field supports newlines with `\n` in the JSON body