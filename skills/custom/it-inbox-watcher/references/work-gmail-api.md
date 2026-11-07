# Work Gmail API notes

Token: `/home/liam/.hermes/profiles/orchestrator/google_token_work.json`
`ltest@nomma.net` — work Gmail for IT-inbox watcher and direct API operations.

## Token scope capability

| Operation | Works? | Notes |
|-----------|--------|-------|
| `users().messages().list()` | Yes | Any query, paginate with `pageToken` |
| `users().messages().get()` | Yes | `format="metadata"` with `metadataHeaders` for headers |
| `users().labels().list()` | Yes | |
| `users().labels().create()` | Yes | |
| `users().messages().batchModify()` | Yes | Add/remove labels on up to 1000 ids at a time |
| `users().settings().filters().create()` | No | 403 insufficient scopes — no `gmail.settings` scope |
| Sending / drafts | Yes | Via `google_api.py` helper (threadId, body file) |

Scope granted: `gmail.modify` (read, write, label, trash) but NOT `gmail.settings` (filters, forwarding, IMAP settings).

## Authority pattern

```python
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

creds = Credentials.from_authorized_user_file(
    "/home/liam/.hermes/profiles/orchestrator/google_token_work.json")
if creds and creds.expired and creds.refresh_token:
    creds.refresh(Request())
svc = build("gmail", "v1", credentials=creds)
```

## Running from the execute_code kernel

googleapiclient imports from the execute_code kernel without the google-workspace venv by
prepending the app venv's site-packages first:

```python
import sys
sys.path.insert(0, '/app/venv/lib/python3.14/site-packages')
from googleapiclient.discovery import build
```

The authority pattern above works unchanged after that import line; the scratch dir
(`/home/liam/.hermes/cache/scratch`) is the right place to persist enumerated id/metadata JSON
so a later sweep step can resume without re-listing.

## Quota: per-user units per MINUTE, and gets are what burn it

`users().messages().get()` costs far more than `list()`. A burst of 100+ gets inside one minute
dies with:

```
403 Quota exceeded for quota metric 'Total Query Cost' and limit 'Units per minute per user'
```

Rules that keep a sweep alive:

- Enumerate ids FIRST and persist them (`json.dump` to the scratch dir) before touching metadata. A
  quota death mid-scan should cost a retry, not the whole enumeration.
- Sample, do not enumerate: 25 newest + a few spread + 5 oldest is enough to answer "what is going on"
  for any alert family. Full-body reads are for 3-4 messages, one per family.
- `time.sleep(1.5)` to `2.5` between `get()` calls, `time.sleep(5)` between `list()` pages, and on a
  403 sleep ~20s and retry the same id up to 3 times. The window refills in a minute.
- Persist as you go (`rows[i] = headers`, dump after the loop) so a later failure resumes instead of
  restarting the scan.

## Batch-apply a label to existing messages

1. Find or create the label:
   ```python
   labels = svc.users().labels().list(userId="me").execute()["labels"]
   lid = next((l["id"] for l in labels if l["name"] == NAME), None)
   if not lid:
       lid = svc.users().labels().create(userId="me", body={"name": NAME}).execute()["id"]
   ```

2. List all matching messages (paginate 500 at a time):
   ```python
   ids, page = [], None
   while True:
       kw = {"userId": "me", "q": "from:sender@example.com", "maxResults": 500}
       if page: kw["pageToken"] = page
       r = svc.users().messages().list(**kw).execute()
       ids += [m["id"] for m in r.get("messages", [])]
       page = r.get("nextPageToken")
       if not page: break
   ```

3. Apply in batches of 1000:
   ```python
   for i in range(0, len(ids), 1000):
       svc.users().messages().batchModify(
           userId="me", body={"ids": ids[i:i+1000], "addLabelIds": [lid]}).execute()
   ```

## Reading an alert body

`format="full"` responses are nested: walk `payload.parts` for `text/plain` and base64url-decode its
`body.data`; fall back to `payload.body.data` for single-part mail. Alert mailers (italert) put the
whole decoded event in that text body, which is where the evidence lives.

## Python inline quoting pitfall

When running `python3 -c "..."` via the terminal tool, the shell interprets `\"` as an escaped double-quote (continuing the string), NOT as a Python escape sequence.
This breaks f-strings containing escaped quotes:

```
# BROKEN — shell turns \" into a literal double-quote inside the string
python3 -c "
print(f\"Value: {headers.get(\\\"key\\\")}\")
"   # → SyntaxError: unexpected character after line continuation character
```

Fix: use variables and comma-print or `.format()` instead of f-strings with embedded escaped quotes:

```python
# WORKS — no escaped quotes in the f-string
python3 -c "
d = headers.get('key', '')
print(f'Value: {d}')
"
```

Or, for multi-line scripts that need many interpolations, write a temp `.py` file to scratch and run it. Single quotes in the shell delimiter (`python3 -c '...'`) are another option but break when the Python code itself contains single quotes (common in dict key lookups).

## Limitations

- No server-side filter creation — can't auto-tag new mail by sender with current token.
- To get filter capability the token must be re-authed with the `https://mail.google.com/` scope or `gmail.settings` — user does this by visiting the consent URL.
- `resultSizeEstimate` from list() is an estimate, not exact. Count by enumerating all pages.

## Unread / inbox counts

Instant authoritative counts without enumeration:

```python
svc.users().labels().get(userId="me", id="INBOX").execute()  # messagesUnread, messagesTotal
```

For a subject list of the unread, enumerate `is:unread in:inbox` (paginate); report the label
count as the number and treat any disagreement between the two as mail arriving mid-scan, not an
error. `in:inbox newer_than:2d` style queries return whatever the window matches, so quote the
enumeration count when the user asks "how many in the last N hours" — resultSizeEstimate is always
an upper bound.
