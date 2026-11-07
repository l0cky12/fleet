# Gmail Thread Reply Watcher (Cron Pattern)

Silent-until-spoken cron job that monitors a Gmail thread for a reply from someone other
than you and alerts when a new external message appears. The watcher script stays quiet unless
there is something to say, so the cron agent wakes only when actionable output is produced.

## When to use this pattern

Use when the user asks to be notified when someone replies to a specific email thread
("let me know when X responds", "tell me when Y replies"), especially for threads that
may see a response within hours or days.

## How it works

1. A Python script runs on a cron schedule (every 10m recommended for day-of, every
   hour for long-running threads).
2. The script authenticates to Gmail via the existing work or personal token, fetches the
   thread by subject, and compares the current message IDs against a JSON state file.
3. If no new messages from external senders are found, the script prints nothing (stdout
   empty — cron delivers nothing). If a new external reply is found, the script prints
   the sender, date, and snippet.
4. The cron job is created with `script:` pointing at the watcher and an agent `prompt:`
   that tells the agent what to do when output appears. `no_agent` is false (the default)
   so the script output triggers the agent to summarize and present the reply.

## Script template

```python
#!/usr/bin/env python3
"""
Gmail thread reply watcher.  Silent when nothing changes;
prints reply details when a new external message arrives.

Adapt: THREAD_SUBJECT, TOKEN_PATH, STATE_FILE
"""
import sys, json, os
sys.path.insert(0, '/app/venv/lib/python3.14/site-packages')

from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

THREAD_SUBJECT = 'DC05 to DC02 migration timeline'  # has to be an EXACT subject match
TOKEN_PATH = '/home/liam/.hermes/profiles/orchestrator/google_token_work.json'
STATE_FILE = '/home/liam/.hermes/cache/scratch/<thread_identifier>_reply_state.json'

with open(TOKEN_PATH) as f:
    tok = json.load(f)
creds = Credentials.from_authorized_user_info(tok, tok.get('scopes', []))
if creds.expired and creds.refresh_token:
    creds.refresh(Request())
    with open(TOKEN_PATH, 'w') as f:
        f.write(creds.to_json())
svc = build('gmail', 'v1', credentials=creds)

r = svc.users().threads().list(userId='me', q=f'subject:"{THREAD_SUBJECT}"').execute()
threads = r.get('threads', [])
if not threads:
    sys.exit(0)  # thread gone/not found — silent

tid = threads[0]['id']
th = svc.users().threads().get(userId='me', id=tid).execute()
messages = th.get('messages', [])

last_seen = []
if os.path.exists(STATE_FILE):
    try:
        with open(STATE_FILE) as f:
            last_seen = json.load(f).get('seen_ids', [])
    except Exception:
        last_seen = []

# First run: seed state and exit silently
if not last_seen:
    os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
    with open(STATE_FILE, 'w') as f:
        json.dump({'seen_ids': [m['id'] for m in messages]}, f)
    sys.exit(0)

new_replies = []
for m in messages:
    mid = m['id']
    if mid not in last_seen:
        headers = {h['name'].lower(): h['value']
                   for h in m.get('payload', {}).get('headers', [])}
        sender = headers.get('from', '')
        # Skip messages from the canonical sender (your name/email that sent the original)
        if 'ldecareaux' not in sender.lower() and 'liam' not in sender.lower():
            new_replies.append((m, headers))

if new_replies:
    print('NEW REPLY on "' + THREAD_SUBJECT + '" thread:')
    for m, h in new_replies:
        print('From: ' + h.get('from', '?'))
        print('Date: ' + h.get('date', '?'))
        print('Snippet: ' + (m.get('snippet', '') or ''))
        print('---')
    # Update state
    with open(STATE_FILE, 'w') as f:
        json.dump({'seen_ids': [m['id'] for m in messages], 'notified': True}, f)
```

## Create the cron job

```bash
# Install script
chmod +x /home/liam/.hermes/scripts/<watcher-name>.py
# Test run — must print nothing on first invocation
/home/liam/.hermes/scripts/<watcher-name>.py
```

Then create the cron job (via `cronjob_manage create`, not manually):

- **schedule:** `every 10m` for threads expected to reply same-day, `every 1h` otherwise.
- **script:** path to the watcher script.
- **prompt:** "A new reply arrived on the 'THREAD_SUBJECT' email thread. Summarize who
  responded and what they said, and alert Liam."
- **deliver:** `bot-chat` (alerts in the Bot Chat).
- **attach_to_session:** true (so Liam can reply to the alert in the same thread).

## Pitfalls

- **Subject match must be exact.** `=subject:` has a bug in Gmail's API — `subject:` with
  a partial match may catch wrong threads. Use the thread ID directly via
  `users().threads().get(userId='me', id=THREAD_ID)` when the id is known at write-time.
  Fall back to exact `subject:"QUOTED"` when the id is dynamic.
- **Token expiration:** a cron job that skips token refresh may silently fail. The script
  refreshes on startup (check the `gmail.account` refresh logic) — if the cron job's token
  has no refresh token, the job dies on the first expiry. Create the job with a token that
  has `offline` access type.
- **State file in scratch:** `/home/liam/.hermes/cache/scratch/` is pruned of entries
  idle 24h. For threads that may take weeks, persist the state file under
  `/home/liam/.hermes/cache/` or a project directory.
- **Thread's initial message is one you sent.** The seed logic exits silently, so the
  first run captures all existing messages as baseline. External replies that arrived
  before the first run ARE caught on the second run because the seed recorded only your
  outbound message ID; the third-party replies were already in the thread and will appear
  on tick 2. To capture them on the first real alert, seed the state file with a one-hour
  `newer_than` filter or force a dry run after creation.
- **Monitor-gating alternative:** instead of a Python script, you can use
  `cronjob_manage`'s native `monitor:` change-detector. The cron engine fetches a URL
  or runs a cheap shell script each tick; output identical to the previous tick skips
  the agent run entirely. But a Gmail API call ready-made needs the Python client, so
  `script:` (this pattern) is simpler than crafting a shell pipeline that reproduces
  OAuth token refresh.
- **`deliver=bot-chat` requires `attach_to_session=true`** for the user to continue
  the conversation from the notification. Without it, the cron output is one-way.
- **Multiple threads:** create one script + one cron job per thread. Each needs its own
  state file.
