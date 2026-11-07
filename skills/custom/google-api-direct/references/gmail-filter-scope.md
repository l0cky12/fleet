# Gmail Filter Creation Scope

## The Limitation

The `gmail.modify` scope **does not** include permission to create or manage
Gmail filters. Filter CRUD operations require:

```
https://www.googleapis.com/auth/gmail.settings.basic
```

Attempting `service.users().settings().filters().create()` with only
`gmail.modify` returns:
```
HttpError 403: Request had insufficient authentication scopes.
Insufficient Permission
```

## What gmail.modify CAN do

- Read and send messages
- Add/remove labels on existing messages (including batch modify)
- Archive, trash, mark read/unread
- Draft and send replies

## What requires gmail.settings.basic

- Create/update/delete filters
- Change forwarding settings
- Update IMAP/POP settings
- Update vacation responders
- Manage delegates

## Workarounds

### Option A: Re-auth with settings scope

1. Add `https://www.googleapis.com/auth/gmail.settings.basic` to the
   `SCOPES` list in the token's scope manifest
2. Run `setup.py --revoke` then `setup.py --auth-url` again
3. Re-authorize in browser — the consent screen will now include settings
   management
4. The resulting token has both `gmail.modify` and `gmail.settings.basic`

### Option B: Manual filter creation (no re-auth)

Provide the user with exact search queries to paste into
Gmail Web → Settings → Filters → Create new filter:

| Label | Search query |
|-------|-------------|
| Action | `from:(it@nomma.net testit@nomma.net)` OR `subject:IT` |
| Alerts | `from:(italert@nomma.net noreply@securly.com healthchecks.io)` |
| Vendor | `from:(vivacitytech.com action1.com)` |
| Admin | `from:(mmoore@nomma.net along@nomma.net allstaff@nomma.net)` |

After pasting → "Create filter" → check "Skip Inbox (Archive it)",
"Apply label", pick the label → Done.

### Option C: Only apply labels, skip filters entirely

Use the `users().messages().batchModify()` API to label existing messages
by search criteria, then rely on user's manual habit for future mail.
This is the lowest-friction approach when re-auth isn't desirable.

## Checking Current Scopes

```python
import json
with open('/path/to/google_token.json') as f:
    data = json.load(f)
print(data.get('scopes', []))
```