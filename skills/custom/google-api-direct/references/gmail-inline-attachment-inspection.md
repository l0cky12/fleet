# Gmail inline attachment inspection

Use this reference when a Gmail task asks for read-only retrieval and visual inspection of an inline image.

## Evidence-first workflow

1. Select the Gmail account explicitly. Message IDs are account-scoped; if a direct `get` returns 404, search the candidate account(s) and retry with the account that returns the message.
2. Read the message metadata and confirm the exact message ID, sender, subject, and attachment context.
3. For MIME details, fetch the message directly with `users.messages.get(userId="me", id=MESSAGE_ID, format="full")`. Do not rely solely on the thin CLI wrapper: its body field may be empty and may omit MIME parts.
4. Recursively walk `payload` and `payload.parts`. Match the requested attachment by filename, MIME type, size, and/or `Content-ID` (for example `cid:ii_...`). Record the Gmail `attachmentId` and reported size.
5. Retrieve only that attachment with `users.messages.attachments.get`. URL-safe base64-decode the `data` field, write it to a temporary local path, and verify the decoded byte count equals Gmail's reported size. A `file`/image parser check is useful evidence.
6. Inspect the local image with the vision tool. Describe only visible text and UI elements. Do not infer an application's identity or safety approval from an ambiguous screenshot.
7. Remove temporary message JSON, image files, and other artifacts after inspection unless the user explicitly requests retention.

## Safety boundaries

- Read-only Gmail operations only: no labels, read-state changes, replies, drafts, sends, or deletes.
- Do not open URLs found in message bodies or screenshots.
- Do not execute, install, or launch downloaded content. Image inspection is allowed; software execution is not.
- A visible installer or Windows feature prompt is not evidence that the requested software is approved. If the requesting application is not visible, ask the sender for its name and the task they were performing.

## Evidence checklist for the final response

Report:

- whether retrieval succeeded;
- message ID and attachment metadata (filename, MIME type, Content-ID, reported size);
- verifiable local image path and decoded byte count, or state that temporary files were removed after inspection;
- visible feature/software name and readable prompt details;
- confidence and limitations;
- a concise draft that is clearly marked as proposed and is not claimed to be saved/sent;
- explicit confirmation that no link was opened, software was installed/executed, or Gmail content was modified.

## Reusable direct-client skeleton

```python
import base64, pathlib
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials

message_id = "MESSAGE_ID"
credential_path = "/absolute/path/to/google_token_work.json"
output_path = pathlib.Path("/tmp/gmail-inline-image.png")
creds = Credentials.from_authorized_user_file(credential_path)
gmail = build("gmail", "v1", credentials=creds)
message = gmail.users().messages().get(
    userId="me", id=message_id, format="full"
).execute()

# Walk message["payload"] recursively and select the requested MIME part.
# Then retrieve only its attachmentId:
attachment = gmail.users().messages().attachments().get(
    userId="me", messageId=message_id, id=attachment_id
).execute()
data = base64.urlsafe_b64decode(attachment["data"] + "===")
output_path.write_bytes(data)
assert len(data) == expected_size
```

Use the actual account token and exact attachment ID discovered from the MIME tree; never guess an attachment ID.
