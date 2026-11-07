# OAuth-backed profile skill setup

Use this reference when a profile-local skill needs user-authorized OAuth credentials.

## Safe setup sequence

1. Verify the client JSON path without printing contents; set owner-only permissions before use.
2. Check imports first. If system Python lacks `pip`, create an isolated user venv outside the Hermes profile runtime, for example `~/.local/share/<integration>-venv`, and install only the documented client libraries there.
3. Parse client JSON structurally without logging secrets. If a valid first JSON object is followed by harmless trailing bytes, use `JSONDecoder().raw_decode()` and pass the object to the library's in-memory `from_client_config()` API. Repair the file only when explicitly authorized, then revalidate JSON and permissions.
4. Request exactly the skill's documented scopes. Do not add send, full-mailbox, or unrelated scopes. Verify the resulting token's scope set without displaying token values.
5. If `run_local_server()` cannot launch a browser, use `open_browser=False`, keep the callback server alive, and give the user a temporary authorization URL to open manually. Prefer the URL that includes the callback server's actual `redirect_uri` and state; do not reuse an earlier URL generated before the local server selected its port/state. Never ask the user to paste an authorization code, callback URL, access token, or refresh token into chat. If a user nevertheless supplies a callback URL, deliver it directly to the waiting localhost callback without logging its query string.
6. Save the token only at the documented path with mode `600`. Verify existence, ownership, file mode, JSON validity, and exact scopes without printing secrets.
7. Report OAuth completion separately from profile/config validation. Do not test the live mailbox during setup unless the user explicitly requests a separate read-only operation.

## Verification checklist

- `client_secret.json`: valid JSON, owner-only permissions
- Dependencies: importable in the isolated venv
- Token: exists, mode `600`, valid JSON, exact requested scopes
- No token contents, client secrets, authorization codes, or callback query strings in logs or chat
- No email writes, sends, OAuth revocations, or unrelated API operations during setup
