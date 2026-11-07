# System-level Google API Access (hermeswebui fallback)

Use when the google-workspace venv is broken (python3.13 site-packages
with python3.12 symlink — common on systems running as `hermeswebui`).

## One-time setup

### Option A: pip3 install (system-level)

```bash
pip3 install google-api-python-client google-auth-httplib2 google-auth-oauthlib
python3 -c "from googleapiclient.discovery import build; print('ok')"
```

### Option B: Use `/app/venv` (ready-made, no install needed)

On this LXC, `/app/venv/bin/python` (Python 3.14) has `googleapiclient` and all
dependencies pre-installed. This is faster than pip3 install when you just
need to run a one-off script:

```bash
/app/venv/bin/python -c "from googleapiclient.discovery import build; print('ok')"
```

Use this interpreter directly when writing scratch scripts for Calendar, Tasks,
Gmail, Drive operations — the token path needs no adjustment (same
`google_token_personal.json` paths work for both python3 and `/app/venv/bin/python`).

## Token path

On hermeswebui systems, tokens live at the **profile level**, not global:

```
/home/hermeswebui/.hermes/profiles/<profile>/google_token_personal.json
/home/hermeswebui/.hermes/profiles/<profile>/google_token_work.json
```

The global `~/.hermes/google_token_personal.json` also exists but is a
copy of the same token.

## Full working pattern (Google Tasks)

```python
import json
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

TOKEN_PATH = '/home/hermeswebui/.hermes/profiles/orchestrator/google_token_personal.json'

with open(TOKEN_PATH) as f:
    token_data = json.load(f)

creds = Credentials.from_authorized_user_info(
    token_data, token_data.get('scopes', [])
)

if creds.expired and creds.refresh_token:
    creds.refresh(Request())
    with open(TOKEN_PATH, 'w') as f:
        f.write(creds.to_json())

service = build('tasks', 'v1', credentials=creds)

# List task lists
tasklists = service.tasklists().list().execute()
for tl in tasklists.get('items', []):
    print(f"[{tl['id']}] {tl['title']}")

# Get active tasks from 'My Tasks'
my_tasks_id = next(
    tl['id'] for tl in tasklists.get('items', [])
    if tl['title'] == 'My Tasks'
)
tasks = service.tasks().list(
    tasklist=my_tasks_id,
    showCompleted=False,
    showHidden=False,
    maxResults=100
).execute()
```

## Token scope check

Before calling an API, verify the required scope is present:

```python
with open(TOKEN_PATH) as f:
    token_data = json.load(f)
print(token_data.get('scopes', []))
```

The personal token typically has: calendar, contacts.readonly, documents,
drive, gmail.modify, gmail.send, spreadsheets, tasks, gmail.readonly.

## Fallback route for any API

1. `pip3 install google-api-python-client` (system-level), **or** use `/app/venv/bin/python` which already has it
2. Use system `python3` or `/app/venv/bin/python` — NOT the broken-profile venvs (`/home/liam/.hermes/venvs/*/bin/python` have dead python3 symlinks on this LXC)
3. Point `TOKEN_PATH` at the profile-level token file
4. Build the API service with `build(api_name, api_version, credentials=creds)`