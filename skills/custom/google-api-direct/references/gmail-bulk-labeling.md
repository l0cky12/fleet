# Bulk Gmail Labeling via Search + batchModify

When you need to apply a new label to thousands of existing messages
(e.g., migrating from an old label system), use Gmail search queries
combined with `batchModify` — it's 10-100x faster than iterating
messages one by one.

## Pattern

```python
from googleapiclient.discovery import build

def bulk_label(service, source_label, query_suffix, target_label_id, max_batches=15):
    """
    Find all messages in source_label matching query_suffix,
    apply target_label_id in batches of 1000.
    """
    all_ids = []
    page_token = None

    for batch in range(max_batches):
        results = service.users().messages().list(
            userId='me',
            q=f'label:"{source_label}" {query_suffix}',
            maxResults=500,
            pageToken=page_token
        ).execute()
        msgs = results.get('messages', [])
        if not msgs:
            break
        all_ids.extend(m['id'] for m in msgs)
        page_token = results.get('nextPageToken')
        if not page_token:
            break
        time.sleep(0.5)

    # Apply in batches of 1000 (API limit)
    for i in range(0, len(all_ids), 1000):
        batch = all_ids[i:i+1000]
        service.users().messages().batchModify(
            userId='me',
            body={'ids': batch, 'addLabelIds': [target_label_id]}
        ).execute()
        time.sleep(0.5)

    return len(all_ids)
```

## Usage Examples

### Label by sender across an archive
```python
bulk_label(service, 'NOMMA 2025-2026',
           '(from:italert@nomma.net OR from:noreply@securly.com)',
           alerts_label_id)
```

### Label by subject prefix
```python
bulk_label(service, 'Ticket',
           'subject:IT',
           action_label_id)
```

### Label by domain
```python
bulk_label(service, 'All Mail',
           'from:(*@vivacitytech.com OR *@action1.com)',
           vendor_label_id)
```

## Key Details

- **batchModify** accepts up to **1000 IDs** per call
- **search results** return up to **500 per page**; paginate with `nextPageToken`
- Add `time.sleep(0.5)` between API calls to stay within rate limits
- The search query syntax is the same as Gmail's web search:
  `label:"Source" (from:domain OR subject:pattern)`
- Messages can have **multiple labels** — adding a new label doesn't
  remove existing ones (use `removeLabelIds` if you want to migrate)
- For very large archives (>5000 messages), you may need to split by
  date range: `label:"X" before:2024/1/1`

## Flag-only bulk changes (read/unread)

The same search + `batchModify` shape works for read-state updates — mark an
entire inbox read in one pass, no per-message round trips:

```python
def unread_ids(svc, query):
    ids, tok = [], None
    while True:
        res = svc.users().messages().list(userId="me", q=query, maxResults=500, pageToken=tok).execute()
        ids += [m["id"] for m in res.get("messages", [])]
        tok = res.get("nextPageToken")
        if not tok:
            return ids

ids = unread_ids(svc, "in:inbox is:unread")
for i in range(0, len(ids), 1000):
    svc.users().messages().batchModify(userId="me", body={"ids": ids[i:i+1000], "removeLabelIds": ["UNREAD"]}).execute()
remaining = len(unread_ids(svc, "in:inbox is:unread"))
assert remaining == 0
```

- Mark read = `removeLabelIds: ["UNREAD"]`; mark unread = `addLabelIds: ["UNREAD"]`. This touches flags only — no send/delete/move/label side effects.

## Combined: Archive + mark read in one pass

Move messages out of the inbox, into a label, and mark them read in a single
`batchModify` call. This is the common user request for alert noise or triaged
threads: "move these emails out of my inbox and mark them read".

```python
def archive_and_mark_read(svc, label_id, ids_batch):
    """Move batch out of INBOX, add label, mark read in one call."""
    svc.users().messages().batchModify(userId="me", body={
        "ids": ids_batch,
        "addLabelIds": [label_id],
        "removeLabelIds": ["INBOX", "UNREAD"],
    }).execute()
```

### Full workflow: find all unread inbox messages from a sender, then batch-archive

```python
import json
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

tok = json.load(open("/home/liam/.hermes/profiles/orchestrator/google_token_work.json"))
creds = Credentials(
    token=tok.get("token") or tok.get("access_token"),
    refresh_token=tok.get("refresh_token"),
    token_uri="https://oauth2.googleapis.com/token",
    client_id=tok.get("client_id"),
    client_secret=tok.get("client_secret"),
    scopes=tok.get("scopes"),
)
svc = build("gmail", "v1", credentials=creds)

# Collect all matching messages (paginated)
ids, page = [], None
while True:
    res = svc.users().messages().list(userId="me",
        q="from:alert@example.com in:inbox",
        pageToken=page).execute()
    ids += [m["id"] for m in res.get("messages", [])]
    page = res.get("nextPageToken")
    if not page:
        break

# Batch in chunks of 500
for i in range(0, len(ids), 500):
    svc.users().messages().batchModify(userId="me", body={
        "ids": ids[i:i+500],
        "addLabelIds": ["Label_37"],  # target label ID
        "removeLabelIds": ["INBOX", "UNREAD"],
    }).execute()

# Verify
remaining = svc.users().messages().list(userId="me",
    q="from:alert@example.com in:inbox").execute()
assert len(remaining.get("messages", [])) == 0
print(f"Archived {len(ids)} messages")
```

**Token paths**: `google_token_work.json` for work, `google_token_personal.json` for
personal. Use the Credentials constructor with explicit keys (token, refresh_token,
client_id, client_secret, scopes) — the token file stores `token` as the access
token key, not `access_token`, so `from_authorized_user_info` may misinterpret it.
- **Guard the account BEFORE the first batch** — `batchModify` against the wrong account is silent: 700+ messages can be flagged before any error surfaces. Assert identity via `getProfile` (see `google-multi-account` "Hard write gate") and `sys.exit` on a domain mismatch. A batch-capable script must never resolve its token via `os.environ.setdefault("HERMES_HOME", ...)` — a pre-exported `HERMES_HOME` points at the wrong profile's token (personal instead of work).
- Always read back with the same query and assert the count (0 for mark-read) before reporting success.

## Limitations

- Search within a label doesn't index labels on messages that are in
  TRASH or SPAM
- The API returns at most ~10,000 results per query (use date-range
  splitting for larger archives)
- **batchModify CAN combine addLabelIds and removeLabelIds in one call** —
  simultaneously add a label and remove INBOX + UNREAD (archive + mark read).
  Shorter, faster, fewer API calls. This works despite older documentation
  stating you need two separate calls.