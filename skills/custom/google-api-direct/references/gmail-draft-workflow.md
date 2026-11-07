# Gmail Draft Workflow — Liam's Preferences

## Tone Selection

**Internal colleagues (@nomma.net)** — informal, conversational. No time-based greeting.
- Greeting: `Hey [FirstName],`
- Signature: just `Liam` (no org line)
- Body: short, direct, just links and what they are

**External contacts / non-NOMMA** — formal, with title and full signature.
- Greeting: `Good morning` (before noon) / `Good afternoon` (noon+)
- Recipient title: Ms./Mr. + Last Name (e.g. `Ms. Williams`)
- Signature: `Liam Decareaux` + `NOMMA IT`

**MCJROTC / military staff (@nomma.net, rank-titled, e.g. GySgt/MGySgt/Col)** — terse, LAST NAME ONLY on both sides.
- Greeting: `[LastName],` (e.g. `Cancino,`) — no first name, no "Hey", no time-based greeting
- Signature: just `Decareaux` (last name only)
- Body: one or two short lines, to the point; match the sender's directness and brevity
- Always READ the original email first to mirror its tone, and reply on the SAME thread
  (preserve the original Message-ID in In-Reply-To/References, subject prefixed `Re: `).

## User's Draft Formatting Rules

| Rule | Value |
|------|-------|
| Delivery | **Draft only** — never send. User reviews and sends manually. |
| Threading | Always reply within the same thread (use `threadId`, `In-Reply-To`, `References` headers) |

## Python Pattern — Create Plain-Text Draft (New Message, Not a Reply)

For a brand-new email (no parent thread), use `EmailMessage` from the stdlib — simpler than `MIMEText`/`MIMEMultipart` and sufficient for plain text:

```python
from email.message import EmailMessage
import base64, json
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

ACCOUNT = "work"  # or "personal"
TOKEN_PATH = f"/home/liam/.hermes/google_token_{ACCOUNT}.json"

with open(TOKEN_PATH) as f:
    token_data = json.load(f)

# Use the token's OWN stored scopes — never hardcode a scope list
creds = Credentials.from_authorized_user_info(
    token_data, token_data.get("scopes", [])
)
svc = build("gmail", "v1", credentials=creds)

msg = EmailMessage()
msg["To"] = "recipient@example.com"
msg["Subject"] = "Subject line"
msg.set_content(
    "Mr. Recipient,\n\n"
    "Body paragraph.\n\n"
    "Thanks,\n\n"
    "From,\n"
    "Liam Decareaux"
)

raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
draft = svc.users().drafts().create(
    userId="me",
    body={"message": {"raw": raw}}
).execute()
print("DRAFT_ID:", draft["id"])
```

No `In-Reply-To`, no `References`, no `threadId` — those are for reply drafts only.

## Python Pattern — Create/Update Draft Reply

### 1. Get the latest message in the thread

```python
results = service.users().messages().list(
    userId="me",
    q="from:sender@example.com"
).execute()
msg_id = results["messages"][0]["id"]
msg = service.users().messages().get(
    userId="me", id=msg_id,
    format="metadata",
    metadataHeaders=["Message-ID", "References", "Subject", "From"]
).execute()
headers = {h["name"]: h["value"] for h in msg["payload"]["headers"]}
subject = headers.get("Subject", "")
msg_id_header = headers.get("Message-ID", "")
thread_id = msg["threadId"]
```

### 2. Delete any existing draft to the same recipient

```python
old_drafts = service.users().drafts().list(userId="me").execute()
for d in old_drafts.get("drafts", []):
    draft_msg = service.users().drafts().get(userId="me", id=d["id"]).execute()
    dl_headers = {h["name"]: h["value"] for h in draft_msg["message"]["payload"]["headers"]}
    if dl_headers.get("To", "") == "recipient@example.com":
        service.users().drafts().delete(userId="me", id=d["id"]).execute()
```

### 3. Build MIME reply message

```python
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

hour = datetime.now().hour
greeting = "Good morning" if hour < 12 else "Good afternoon"

reply_body = f"""{greeting} Ms. RecipientLast,

Body text here.

Thanks,
Liam Decareaux
NOMMA IT
"""

mime_msg = MIMEMultipart("alternative")
mime_msg["To"] = "recipient@example.com"
mime_msg["Subject"] = f"Re: {subject}"
mime_msg["In-Reply-To"] = msg_id_header
mime_msg["References"] = f"{refs} {msg_id_header}".strip()
mime_msg.attach(MIMEText(reply_body, "plain"))

raw = base64.urlsafe_b64encode(mime_msg.as_bytes()).decode("utf-8")
```

### 4. Save draft

```python
draft = service.users().drafts().create(userId="me", body={
    "message": {"raw": raw, "threadId": thread_id}
}).execute()
```

## Full Thread History Fetch

When you need to read all messages in a thread (e.g. to see the latest quote or prior context):

```python
thread = service.users().threads().get(userId="me", id=thread_id, format="full").execute()
for m in thread["messages"]:
    headers = {h["name"]: h["value"] for h in m["payload"]["headers"]}
    frm = headers.get("From", "")
    date = headers.get("Date", "")
    # Get body — see get_body() in references/gmail-body-extraction.md
```

## Common Pitfalls

- **Token path**: Work token is at `/home/liam/.hermes/profiles/orchestrator/google_token_work.json`. Use absolute path, not `~`.
- **Venv**: Always use `/home/liam/.hermes/venvs/google-workspace/bin/python3`
- **Tone selection**: Check recipient domain then role. Internal civil staff `@nomma.net` → informal (Hey FirstName, just Liam). MCJROTC/military staff → terse, LAST NAME only (Cancino, / Decareaux). External → formal (Good morning, Ms./Mr. LastName, full signature). Default to formal when unsure; the user will correct down, not up.
- **No send**: User explicitly prohibits sending — always save as draft only
- **Thread linking**: Always include `In-Reply-To` and `References` headers so the draft appears in the correct thread