# Gmail Exact-Label Application (discipline + thread resolution)

Use when applying an APPROVED label to a SPECIFIC approved list of threads
or messages in Gmail, without touching read/archive/deletion state. The
defining constraints are narrow scope and non-mutation of anything except
the single target label.

## Hard-rule discipline

- Apply ONLY the approved label to ONLY the approved threads. Never
  broaden to related messages/threads beyond the list.
- Do NOT change UNREAD/INBOX (read/unread, archive). Do NOT delete.
  Do NOT remove existing labels. Do NOT send/reply/draft.
- NEVER create a label. If a target label is missing, STOP and report —
  do not create it.
- Use a single, exact token path for the correct mailbox. Do not fall
  back to another account's token on 404. Gmail IDs are account-scoped.

## Resolving thread IDs → concrete message IDs

A `userId/me` `threadId:` search operator (`q='threadId:<tid>'`) is
UNRELIABLE — it frequently returns 0 messages even when the thread
exists. Do NOT use it for resolution.

Working resolution methods:

```python
# Method A — threads.get gives every message ID in the thread
t = svc.users().threads().get(userId="me", id=thread_id).execute()
msg_ids = [m["id"] for m in t.get("messages", [])]
# A thread can have MULTIPLE messages; label every one returned.

# Method B — the thread id may itself be a valid message id
g = svc.users().messages().get(userId="me", id=thread_id,
    format="metadata", metadataHeaders=["Subject"]).execute()
print(g.get("threadId"))  # should equal thread_id if that msg belongs to it
```

`threads.get(id)` returns ALL messages in the thread (a thread can have
multiple messages — e.g. two msgs where the short thread prefix is the
first message id). Apply the label to EVERY message returned for that
thread, and report the per-message outcome.

## Preflight → apply → read-back loop (per message)

Snapshot the state you must NOT change BEFORE modifying, then verify it
after:

```python
def apply_exact(svc, msg_id, label_id):
    before = set(svc.users().messages().get(
        userId="me", id=msg_id, format="metadata",
        metadataHeaders=["Subject"]).execute().get("labelIds", []))
    had_unread = "UNREAD" in before
    had_inbox  = "INBOX"  in before
    already = label_id in before
    if not already:
        svc.users().messages().modify(
            userId="me", id=msg_id,
            body={"addLabelIds": [label_id], "removeLabelIds": []}).execute()
    after = set(svc.users().messages().get(
        userId="me", id=msg_id, format="metadata").execute().get("labelIds", []))
    assert label_id in after
    assert ("UNREAD" in after) == had_unread   # proof read state untouched
    assert ("INBOX"  in after) == had_inbox    # proof archive state untouched
    return {"applied_now": not already, "unread_preserved": done, ...}
```

`modify` with `addLabelIds=[...]` and `removeLabelIds=[]` is additive and
adds/removes ONLY labels — it never changes read or archive state. Always
pass an explicit empty `removeLabelIds` so you can never accidentally
strip READ/UNREAD/INBOX.

## Verify the label system exists FIRST

Before attempting any apply loop, enumerate labels and confirm every
target label ID exists:

```python
labels = {l["name"]: l["id"] for l in
          svc.users().labels().list(userId="me").execute().get("labels", [])}
```

If an approved label name is absent from the account (e.g. the task
assumed an `Action` label that was never created), STOP on those threads
rather than creating it, and report the missing label clearly. This is a
partial-completion outcome, not a failure you paper over by creating a
label the user did not authorize.

## CLI gotcha — `--account` is a TOP-LEVEL flag

`google_api.py` takes `--account` on the main parser, BEFORE the
subcommand, NOT on the subcommand:

```bash
# CORRECT
python google_api.py --account work gmail labels
python google_api.py --account work gmail get MESSAGE_ID
# WRONG (fails with "unrecognized arguments: --account work")
python google_api.py gmail labels --account work
```

The default `--account` value is `personal`, so always pass `--account
work` explicitly when the session must target the WORK account to avoid
accidentally operating on the personal token.

## Reporting

Return a per-thread/per-message outcome table [thread ID, message ID(s),
applied label ID, success/fail], label IDs used, count modified, count
read back OK, any 404/warnings, and clearly list any threads that were
blocked and why (e.g. missing label). State that read/archive state was
verified unchanged on all modified messages.