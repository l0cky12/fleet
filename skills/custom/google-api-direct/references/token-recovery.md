# Google Token Recovery — MCP Server Stale Token

## Problem

The google-personal MCP server at `/home/liam/.hermes/google-personal/` stores
its own `token.json`. This token can expire with:

```
google.auth.exceptions.RefreshError: ('invalid_grant: Token has been expired or revoked.', ...)
```

...even when the master token at `~/.hermes/google_token_personal.json` still
has a valid `refresh_token`. This happens because the server's `token.json` is
a snapshot — if it expires and the refresh fails (e.g., the token was re-issued
by re-authing via the master setup), it can't recover on its own.

## Quick Path — Bypass the MCP Server

When the server's token is stale and you just need to get work done (list
tasks, create tasks, etc.), skip the server entirely and use the master token
directly with the Python client:

```python
import json
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

TOKEN = "/home/liam/.hermes/google_token_personal.json"

with open(TOKEN) as f:
    tok_data = json.load(f)

creds = Credentials.from_authorized_user_info(tok_data)
if creds.expired and creds.refresh_token:
    creds.refresh(Request())
    with open(TOKEN, "w") as f:
        f.write(creds.to_json())

service = build("tasks", "v1", credentials=creds)
# Use service directly — no MCP server needed
```

Use the venv at `/home/liam/.hermes/google-personal/.venv/bin/python3`.
After you're done, optionally copy the refreshed token to the server's
`token.json` to fix it for future use (see Recovery Procedure below).

## Recovery Procedure

### Step 1: Check the master token

```bash
cd /home/liam/.hermes/google-personal
.venv/bin/python3 -c "
import json
with open('/home/liam/.hermes/google_token_personal.json') as f:
    tok = json.load(f)
print('Expiry:', tok.get('expiry', 'N/A'))
print('Has refresh_token:', bool(tok.get('refresh_token')))
"
```

### Step 2: Refresh the master token

```bash
cd /home/liam/.hermes/google-personal
.venv/bin/python3 -c "
import json
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request

with open('/home/liam/.hermes/google_token_personal.json') as f:
    tok_data = json.load(f)

creds = Credentials.from_authorized_user_info(
    tok_data, tok_data.get('scopes', [])
)

if creds.expired and creds.refresh_token:
    creds.refresh(Request())
    with open('/home/liam/.hermes/google_token_personal.json', 'w') as f:
        f.write(creds.to_json())
    print('Token refreshed and saved to master')
"
```

### Step 3: Copy refreshed token to the MCP server

```bash
cd /home/liam/.hermes/google-personal
.venv/bin/python3 -c "
import json
with open('/home/liam/.hermes/google_token_personal.json') as f:
    tok = json.load(f)
with open('/home/liam/.hermes/google-personal/token.json', 'w') as f:
    json.dump(tok, f)
print('Server token refreshed from master')
"
```

### Step 4: Verify

The MCP server should now start without credential errors. Test by calling
any Google API via the direct Python approach in the google-api-direct skill.

## Prevention

The server's token.json expires ~1 hour after the last refresh. Since the
server auto-refreshes on each call (see `_credentials()` in server.py), this
shouldn't happen in normal use. It only occurs when:
- The server was idle long enough for the refresh itself to expire
- The token was re-issued (re-auth) between server restarts
- The master token was refreshed externally (different session, different
  profile) and the server's copy wasn't updated

If this becomes frequent, add a cron job that re-copies the master token to
the server's token.json every few hours.