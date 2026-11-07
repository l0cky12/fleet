# Hermes API testing patterns

Hermes-specific recipes for agent-driven acceptance testing. Supplement to
`service-auth-techniques.md` (generic token-minting).

## Session token minting from WEBUI_SECRET

When the target service uses Hermes's HMAC-signed session mechanism:

1. Read the profile's config.yaml and extract `dashboard.basic_auth.secret`.
   This is the signing key — base64-encoded 32 bytes.

2. Decode: `hmac_key = base64.b64decode(secret)` → yields 32 bytes.

3. Construct the JWT payload with Hermes claims (sub, exp, kind, etc.):
   ```python
   import hmac, hashlib, base64, json, time
   payload = {
       "sub": "<user-id>",
       "exp": int(time.time()) + 86400,
       "kind": "access"
   }
   payload_b64 = base64.urlsafe_b64encode(
       json.dumps(payload).encode()).rstrip(b'=').decode()
   sig = hmac.new(hmac_key, payload_b64.encode(), hashlib.sha256).digest()
   sig_b64 = base64.urlsafe_b64encode(sig).rstrip(b'=').decode()
   token = f"{payload_b64}.{sig_b64}"
   ```

4. Authenticate via `Authorization: Bearer <token>` (REST) or
   `?token=<token>` (WebSocket upgrade).

The exact claims structure depends on the app's auth implementation.
Inspect a real login token first and adjust claims to match.

## Memory store conflict test pattern

Prove `learning.edit` refuses stale edits:

1. Graph entries: `await ws.rpc('learning.graph')` → pick an entry id with its
   fingerprint.
2. Detail: `await ws.rpc('learning.detail', {'id': nid})` — captures fingerprint
   and full text.
3. Modify the target entry's text directly on disk, bypassing the store:
   `open(MEMORY.md).write(...)` — replace its content with something different.
4. Attempt edit with the original id:
   `await ws.rpc('learning.edit', {'id': nid, 'content': '...'})`
5. Expect:
   ```json
   {"ok": false, "message": "memory node id is stale — refresh the graph"}
   ```
   The on-disk modified text must survive (not overwritten).
6. Restore from snapshot: the memory store keeps automatic `.bak` copies of
   MEMORY.md on each mutation. Copy the `.bak` file back and verify with
   byte comparison.

**Pitfall — appending an entry is NOT a conflict.** Fingerprint resolution
handles list shifts. You must alter the *same entry's text* (by fingerprint)
between read and write.

## Persona SOUL API safe restore pattern

```python
# GET returns JSON envelope, not raw text
resp = rest('GET', '/api/profiles/<name>/soul').json()
real_content = resp['content']  # the actual file text

# Modify and PUT back the extracted content
new_content = real_content + '\n\n<!-- test-marker -->'
put = rest('PUT', '/api/profiles/<name>/soul', json={'content': new_content})

# Verify
readback = rest('GET', '/api/profiles/<name>/soul').json()
assert readback['content'] == new_content
assert open(DISK_PATH).read() == new_content

# Restore original
rest('PUT', '/api/profiles/<name>/soul', json={'content': real_content})
get3 = rest('GET', '/api/profiles/<name>/soul').json()
assert get3['content'] == real_content  # fully reverted
```

The server accepts any content without validation — last-write-wins with no
ETag/revision. The app's read-before-write compare is the only guard.

## Cron job lifecycle test pattern

Full CRUD cycle (create paused → edit → trigger → check runs → delete → verify):

1. Create paused job on a spare profile:
   ```
   POST /api/cron/jobs?profile=<name>
   {"name":"test-xxx", "schedule":"0 3 1 1 *", "prompt":"Reply with exactly: ok",
    "paused":true, "deliver":"local", "repeat":"once"}
   ```
2. Read-back: `GET /api/cron/jobs?profile=<name>` → find by name, confirm fields.
3. Edit: `PUT /api/cron/jobs/<jid>?profile=<name>` with `{"updates":{...}}`
4. Trigger: `POST /api/cron/jobs/<jid>/trigger?profile=<name>` (300s timeout)
5. Check runs: `GET /api/cron/jobs/<jid>/runs?profile=<name>&limit=20`
6. Delete: `DELETE /api/cron/jobs/<jid>?profile=<name>`
7. Verify gone: re-list, confirm id absent.

Judge every step with a fresh GET — never trust the mutation response alone.

Key `CronJobCreate` fields:

| Field | Type | Notes |
|-------|------|-------|
| paused | bool | Start paused to avoid accidental fire |
| schedule | str | Required; cron format |
| prompt | str | The agent prompt |
| deliver | str | Default "local" |
| repeat | int\|str\|None | "once"/"forever"/N or null (unlimited) |
| skills | list[str] | Skill names to force-load |
| model/provider/base_url | str | Model pinning |
| script | str | Script path |
| no_agent | bool | Bypass agent loop |

## Memory store size limit

The Hermes memory store enforces a 2,200-character total (sum of all entry
contents plus § delimiters). When the file exceeds this limit:

- `learning.edit` refuses with:
  `"Replacement would put memory at N/2200 chars"`
- Only a `learning.delete` reduces the total — even a shorter replacement
  is refused if the overall total stays over the limit
- The error message includes the exact current total (`N`)
- Detect overshoot by attempting any edit and reading the error

If testing is blocked by an overshot file, report it as a real finding —
the user can delete an unused entry to free headroom.

## WebSocket session timeout

Hermes WS sessions disconnect after ~60s of idle time. When writing harnesses
that interleave server-side file checks between WS RPC calls, include either:
- A periodic keepalive RPC (any valid call resets the idle timer)
- Reconnection logic (capture the session token before the first call so you
  can reconnect)

The disconnect manifests as a connection error on the next RPC, not an
application-level response.
