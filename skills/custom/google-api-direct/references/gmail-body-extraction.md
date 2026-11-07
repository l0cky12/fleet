# Gmail Body Extraction — Full Message Content

The `google_api.py gmail get` command sometimes returns an empty `body` field,
especially for messages with complex MIME structures (inline images, HTML
alternatives, forwarded content). When this happens, use the Google API Python
client directly with `format=full` and recursive MIME part parsing.

## Pattern: extract full body from any message

```python
import json, os, base64
from pathlib import Path
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

# Load credentials (adjust token path as needed)
TOKEN_PATH = "/home/liam/.hermes/google_token_personal.json"
with open(TOKEN_PATH) as f:
    token_data = json.load(f)
creds = Credentials.from_authorized_user_info(
    token_data, token_data.get("scopes", [])
)

service = build("gmail", "v1", credentials=creds)

# Get message with format=full
msg = service.users().messages().get(
    userId="me", id="MESSAGE_ID", format="full"
).execute()

# Recursive MIME part text extractor
def get_text(payload):
    body = ""
    if payload.get("mimeType", "").startswith("text/") and \
       payload.get("body", {}).get("data"):
        body = base64.urlsafe_b64decode(
            payload["body"]["data"]
        ).decode("utf-8", errors="replace")
    if payload.get("parts"):
        for part in payload["parts"]:
            body += get_text(part)
    return body

body = get_text(msg.get("payload", {}))
print(body)
```

## Why this happens

Gmail stores messages in MIME multipart format. The `format=minimal` (default
in `google_api.py`) or `format=metadata` only returns the snippet and
headers. `format=full` returns the complete payload tree, but you still need
to walk the `parts` array to find the text/plain or text/html leaf nodes.

## Key pitfalls

- **Empty body from google_api.py** — Don't treat an empty `body` field as "no
  content." Always fall through to the direct API approach above.
- **HTML vs plaintext** — Prefer `text/plain` parts. If only `text/html` is
  available, strip HTML tags or use a parser like `html2text`.
- **Base64 urlsafe** — Use `base64.urlsafe_b64decode()`, not `base64.b64decode()`.
  Gmail uses URL-safe base64 with `-` and `_` instead of `+` and `/`.
- **Encoded headers** — Headers like `From` and `Subject` may use
  RFC 2047 encoding (`=?UTF-8?B?...?=`). Decode with
  `email.header.decode_header()` if needed.