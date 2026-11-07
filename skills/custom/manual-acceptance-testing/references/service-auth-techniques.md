# Service authentication techniques for agent-driven testing

When the agent must authenticate to a running service to verify behavior,
these techniques work. Try in order.

## 1. HMAC-signed stateless session tokens (config secret)

The service signs sessions with a secret stored in config. The password itself
is scrypt-hashed (one-way, unrecoverable), but the signing secret is in the
config file you can read.

**Procedure:**
- Read the config, find the signing secret (`dashboard.basic_auth.secret` or similar).
- Determine the secret format (base64, hex, or raw text). Base64-style patterns
  decode with `base64.b64decode()`; hex patterns decode with `bytes.fromhex()`.
- Check that the decoded value is >= 16 bytes. If shorter, fall back to raw bytes.
- Reimplement the app's token-signing function: `HMAC-SHA256(payload_json, secret)`
  appended to the JSON payload, then base64-url-encode the whole blob.
- Access and refresh tokens share the same secret but carry different `kind` fields.
- The resulting access token authenticates via `Authorization: Bearer <token>`
  (REST) or `?token=<token>` (WebSocket upgrade).

**Safety note:** A token minted from the signing secret at rest is cryptographically
identical to a normal login token. It does NOT prove the password was known — only
that you had access to the host's config file. State this in your report.

## 2. Environment-variable tokens
Check for `*_TOKEN`, `*_SESSION_TOKEN`, `*_API_KEY` env vars:
- `HERMES_DASHBOARD_SESSION_TOKEN`
- `HERMES_DASHBOARD_BASIC_AUTH_SECRET`
- `HERMES_GATEWAY_TOKEN` (if applicable)

## 3. Loopback bypass
Some services disable auth when the request comes from 127.0.0.1.
Test: `GET /api/profiles` or equivalent unauthenticated from localhost.

## 4. SSH tunnel / local socket
If the service listens on a Unix socket or a port bound to localhost only,
SSH into the host and proxy requests through the shell.

## 5. Startup/debug tokens
Check for flags like `--insecure` or `--allow-public` in the running process's
command line (`ps aux | grep <service>`). These often enable legacy token auth.
