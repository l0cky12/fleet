---
name: ai-cli-proxy-operations
description: "Use when managing the Codex→TeamClaude→Anthropic proxy."
version: 1.0.0
author: hermes-orchestrator
license: MIT
metadata:
  hermes:
    tags: [devops, teamclaude, codex, llm-proxy, monitoring, anthropic]
    related_skills: [headless-cli-daemon-setup, service-reachability-diagnostics]
---

# AI CLI Proxy Operations

## When to Use

Use when the user's AI CLI toolchain routes through a local proxy (TeamClaude, karpeleslab/teamclaude, or similar) rather than directly to an upstream provider. Covers: verifying the pipeline works, accessing the proxy dashboard remotely, configuring Codex through it, building a read-only monitoring tool, and understanding proxy endpoints.

## Topology (Liam's setup)

```
Codex CLI (/home/liam/.codex/config.toml)
  └─ model_provider = "teamclaude"
     └─ base_url = "http://127.0.0.1:3456/backend-api/codex"
        └─ TeamClaude Proxy (@karpeleslab/teamclaude, port 3456)
           └─ upstream = "https://api.anthropic.com"
              └─ Accounts: 5 Anthropic enterprise + 2 Codex accounts
```

The proxy binds to **127.0.0.1:3456** (localhost only) by default. Two deployment methods:

1. **User-session (npm):** `teamclaude server` runs in Liam's SSH session on hermes — survives only as long as the session does (must be restarted after SSH disconnect unless launched in tmux/screen).
2. **Docker container:** Built from the fork at `github.com/l0cky12/teamclaude`, runs as `docker --restart unless-stopped --network host -e TEAMCLAUDE_HOST=127.0.0.1`. Survives reboots and agent disconnects. See [Docker Deployment](#docker-deployment) below.

## Config Locations

| What | Path | Key fields |
|------|------|------------|
| Codex config | `/home/liam/.codex/config.toml` | `model_provider`, `model`, `model_providers.teamclaude` block (has `base_url`) |
| TeamClaude config | `/home/liam/.config/teamclaude.json` | `upstream`, `proxy.port`, `proxy.host`, `proxy.apiKey`, `accounts` array |
| TeamClaude runtime state | `/home/liam/.config/teamclaude.state.json` | `quota[*]` (burn rate, usage, adaptive limits, outside spend); `clients` (active sessions) |
| Codex auth | `/home/liam/.codex/auth.json` | OAuth tokens (never redispatch content) |

## TeamClaude Proxy API Endpoints

All endpoints mount under `/teamclaude/` on port 3456. Operational endpoints (status, quota, control) require `x-api-key` header; the dashboard has its own login gate.

| Endpoint | Method | Auth | Returns |
|----------|--------|------|---------|
| `/teamclaude/dashboard` | GET | Key prompt (stock); password login (non-stock wrapper) | Stock: static HTML; JS prompts for proxy key on 401. Non-stock wrapper may add username/password gate with separate admin credentials. After login, JS fetches status from authenticated endpoints. |
| `/teamclaude/status` | GET | Yes | Full status — routing, usage, accounts, session detail |
| `/teamclaude/quota` | GET | Yes | Lightweight quota summary (tier-weighted) |
| `/teamclaude/reload` | POST | Yes | Reload accounts from config without restart |
| `/teamclaude/probe` | POST | Yes | One-shot quota probe (requires a prober hook) |
| `/teamclaude/switch` | POST | Yes | Move preferred account |

**Auth exemption:** requests from `127.0.0.1` do NOT require `x-api-key` for operational endpoints (`/status`, `/quota`, `/reload`, `/probe`, `/switch`). Requests from any other source must include it for those endpoints. The `/teamclaude/dashboard` login page has its own credential system, independent of the proxy API key.

**API key (Liam's setup):** `tc-nCL0RKdN_xKkoa-fNIy1-JiKmVZvY6Ao` — stored in `config.proxy.apiKey` of teamclaude.json.

## Account Management (Proxy Backend)

TeamClaude proxy accounts are **OAuth tokens**, not classic username/password entries. Each account in `teamclaude.json` has `source: "login"` with stored tokens from the upstream provider (Anthropic/Codex enterprise login). The `teamclaude accounts` CLI manages them:

| Subcommand | Action |
|-----------|--------|
| `teamclaude accounts list` | Show all accounts with UUIDs and source |
| `teamclaude accounts remove <uuid>` | Remove an account (triggers re-auth) |
| `teamclaude accounts add` | Interactive OAuth re-auth flow (opens browser) |
| `teamclaude accounts update <uuid>` | Modify an existing account |

**"Resetting a user's password"** is not a password operation — the user must be removed and re-added to re-authenticate: `teamclaude accounts remove <uuid>` then `teamclaude accounts add`. The new auth flow opens a browser for the upstream OAuth login. There is no "reset password" CLI command.

**Dashboard admin login — NOT a stock TeamClaude feature.** Upstream TeamClaude docs (KarpelesLab/teamclaude, current master) document NO username/password login on the dashboard. Stock behavior: the dashboard loads as static HTML; its JS prompts for the proxy API key (`tc-...`) only when the server refuses a non-key request. Over an SSH tunnel (where the server sees 127.0.0.1), stock TeamClaude shows NO prompt at all — it key-exempts loopback. A username+password form on the dashboard therefore means a non-stock wrapper or auth layer fronts port 3456. Liam's environment shows one: a "liam / Admin" password form with "Forgot your password? Ask an admin to reset it." The credentials are NOT stored in `teamclaude.json` or `teamclaude.state.json` — they come from the companion dashboard project at `~/Projects/teamclaude-dashbaord` which has its own user store (`data/users.json`) and session secret (`data/secret`). To identify what serves the form, run on the host: `ss -tlnp | grep -E ':3456|:8787'` (shows the owning process — the companion dashboard often binds port 8787 instead), and `curl -s http://127.0.0.1:PORT/teamclaude/dashboard | head -50` (whether the HTML contains the form or a reverse proxy injects it). For admin recovery when locked out, see the Companion Dashboard section below.

**Pitfall — status/quota unreachable from Hermes LXC container:** Whether the proxy runs as a user-session npm process or as a Docker container, port 3456 is bound to host-localhost — it is invisible from other LXC/CT containers because their loopback is their own namespace, not the host's. Three reachability paths (first that works):
  1. **pct exec relay through Proxmox host** — the orchestrator's SSH key is accepted for root@pve. Command: `ssh root@192.168.1.123 "pct exec 145 -- runuser -u liam -- curl -s http://127.0.0.1:3456/teamclaude/quota"`.
  2. **SSH tunnel from desktop** — `ssh -L 3456:localhost:3456 liam@hermes`, then browse `http://127.0.0.1:3456/teamclaude/dashboard`.
  3. **curl as liam from the hermes CT host** — `runuser -u liam -- curl -s http://127.0.0.1:3456/teamclaude/...`.
When reporting proxy status, say "proxy unreachable from this context" rather than "proxy is down" — they're different things.

## Remote Access

The proxy binds 127.0.0.1:3456 by default. Three access patterns:

**Option A — SSH tunnel (safe, no config change):**
```bash
ssh -L 3456:localhost:3456 liam@hermes
```
Then open `http://127.0.0.1:3456/teamclaude/dashboard` in the local browser. The dashboard page needs JS to fetch `/teamclaude/status` — that works because the tunnel makes the browser appear local.

**Option B — Bind to all interfaces:**
```bash
teamclaude server --host 0.0.0.0
# or set proxy.host = "0.0.0.0" in teamclaude.json (Docker: -e TEAMCLAUDE_HOST=0.0.0.0)
```
Requires auth (x-api-key) from non-localhost. The stock TeamClaude dashboard JS works fine here — it prompts the user for the key on first 401, stores it in `localStorage`, and sends it as `x-api-key` via same-origin `fetch()` headers on every subsequent status/quota request. This is NOT a CORS limitation because the dashboard page is served from the same origin as the proxy. Only use with a firewall or Tailscale isolating the port. For exposing over Tailscale:

```bash
docker rm -f teamclaude
docker run -d --name teamclaude --restart unless-stopped \
  --network host \
  -e TEAMCLAUDE_HOST=0.0.0.0 \
  -v /home/liam/.config/teamclaude.json:/data/teamclaude.json \
  -v /home/liam/.config/teamclaude.state.json:/data/teamclaude.state.json \
  teamclaude:local
```

**Verification (run all three):**
```bash
# 1. Loopback stays key-exempt (200 expected)
curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:3456/teamclaude/quota

# 2. Tailscale/LAN requires key (401 expected without key)
curl -s -o /dev/null -w '%{http_code}' http://$(tailscale ip -4):3456/teamclaude/quota

# 3. Codex still works through proxy
# codex is at ~/.npm-global/bin/codex — non-interactive shells lack this in PATH
export PATH="$HOME/.npm-global/bin:$PATH" && codex exec 'Reply with exactly: PROXY-OK'
```

**Pitfall — specific Tailscale IP breaks codex:** Binding to `-e TEAMCLAUDE_HOST=100.x.x.x` only makes the proxy listen on that IP, NOT on `127.0.0.1`. Codex on the host connects to `127.0.0.1:3456` and gets connection refused. Always use `0.0.0.0` when any remote access is needed — it binds all interfaces including loopback, preserving codex's key-exempt loopback path.

**Option C — pct exec relay from Proxmox host (Hermes container context):**
```bash
ssh root@192.168.1.123 "pct exec 145 -- runuser -u liam -- curl -s http://127.0.0.1:3456/teamclaude/quota"
```
Use when you lack direct SSH access to `liam@hermes` but have root@pve access. The orchestrator's `id_ed25519` key is authorized on the Proxmox host (192.168.1.123). CT 145 = `hermes`. Use `runuser -u liam --` to run as Liam's user so the localhost auth exemption applies; `su - liam` requests a tty and fails. Endpoints: `/teamclaude/quota` for lightweight usage, `/teamclaude/status` for full status (omit the endpoint parameter from the template above).

## Docker Deployment

Liam's TeamClaude fork at `github.com/l0cky12/teamclaude` can run in Docker, built from the local checkout at `/home/liam/Resource/docker-container/teamclaude/`.

### Before rebuilding: verify image freshness

Do not assume a container is fresh because the local checkout is current. The checkout can be at `origin/master` while the Docker image was built before the last push.

Check before deciding a rebuild is unnecessary:

```bash
# Image creation time vs GitHub remote push time
docker inspect teamclaude:local --format 'image built: {{.Created}}'
gh api repos/l0cky12/teamclaude --jq '.pushed_at'
```

If the image timestamp is older than the repo's `pushed_at`, the container runs stale code even though `git pull` says "Already up to date." Rebuild.

### Build and run

```bash
cd /home/liam/Resource/docker-container/teamclaude
docker build -t teamclaude:local .
docker run -d \
  --name teamclaude \
  --restart unless-stopped \
  --network host \
  -e TEAMCLAUDE_HOST=127.0.0.1 \
  -v /home/liam/.config/teamclaude.json:/data/teamclaude.json \
  -v /home/liam/.config/teamclaude.state.json:/data/teamclaude.state.json \
  teamclaude:local
```

### Why `--network host` (critical)

TeamClaude's loopback auth exemption (requests from `127.0.0.1` skip the `x-api-key` check) only works when the **source IP** is truly loopback. With plain `-p 127.0.0.1:3456:3456`, Docker bridge NAT makes every inbound connection appear to originate from the docker bridge gateway (e.g. `172.17.0.1`), NOT loopback. Codex CLI cannot send the `x-api-key` header, so it would be rejected.

`--network host -e TEAMCLAUDE_HOST=127.0.0.1` binds the proxy to localhost inside the host's network namespace. Codex on the host connects via `127.0.0.1:3456`, the container sees a true loopback source, and the auth exemption applies automatically — no codex config change needed.

### Exposure over Tailscale

When the user asks to reach the dashboard from another Tailscale device: change `TEAMCLAUDE_HOST` to `0.0.0.0` and recreate the container. This binds all interfaces — loopback stays key-exempt (codex unchanged), remote IPs require the proxy API key. The stock dashboard prompts the remote browser for the key once and stores it in `localStorage`.

### Post-redeploy verification

After a rebuild + recreate, confirm the proxy is healthy through three layers:

```bash
# 1. Container reports healthy
docker ps --filter name=teamclaude --format '{{.Names}} {{.Status}}'

# 2. Loopback key-exempt quota endpoint returns 200
curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:3456/teamclaude/quota

# 3. End-to-end through codex
# codex is at ~/.npm-global/bin/codex — non-interactive shells lack this in PATH
export PATH="$HOME/.npm-global/bin:$PATH" && codex exec 'Reply with exactly: PROXY-OK'
# Expect 'PROXY-OK' in the output, ~18-20k tokens used
```

### Pitfalls

- **Port collision with npm instance:** If the npm `teamclaude server` is started while the container is running, it fails to bind because the container already owns port 3456. Stop the container or skip the npm command.
- **State file must exist before first run:** Mounting a single file (not a directory) as a volume — if the host file doesn't exist, Docker creates a *directory* at that path, which breaks the bind mount. Ensure `teamclaude.state.json` exists before the first `docker run`.
- **Container logs are request-quiet by default:** Request-level logging is off in the container. Verify proxy operation via `/teamclaude/quota` or `/teamclaude/status`, not `docker logs`.
- **Codex exec ran through container:** A working codex test produces 18-20k token usage and returns the prompt's expected output. If codex errors with connection refused, check whether the container is running and bound to 127.0.0.1:3456.
- **Binding to 0.0.0.0 does NOT weaken loopback exemption:** Loopback addresses (`127.0.0.1`, `::1`) remain key-exempt regardless of the binding host. Codex continues to work unmodified.

## Monitoring Dashboard Pattern

When building a read-only monitoring tool for the pipeline, use a **single zero-dependency Node.js file** — built-in modules only (`http`, `fs`, `path`). Pattern established at `/home/liam/Projects/ai-monitor/monitor.mjs`:

1. Parse Codex config TOML with a minimal inline parser (it's flat-key, no nesting)
2. Parse teamclaude JSON config
3. Validate provider chain: Codex uses teamclaude → teamclaude upstreams to Anthropic
4. Flag OpenRouter/OpenAI config references (they shouldn't be present)
5. Query teamclaude `/status` and `/quota` endpoints with the API key
6. Serve a dark-themed HTML dashboard that auto-refreshes via JS `fetch()`
7. Handle missing files and unreachable proxy gracefully — show "OFFLINE" / "UNREACHABLE", don't crash

**Key constraint:** all reads are from disk and local proxy queries — no LLM API calls from the monitor itself.

## Companion Dashboard (teamclaude-dashbaord)

The non-stock login form may be served by the companion project at `~/Projects/teamclaude-dashbaord` (exact path spelling — the directory is intentionally missing the second 'o'). This is a standalone Node.js dashboard that wraps the proxy with a user-accounts login system (its own auth, separate from the proxy's `x-api-key`).

### Port detection

The dashboard can bind to several ports depending on deployment:
- **8787** — common when deployed inside the hermes-webui compose stack or as its own container
- **3456** — when run as a wrapper replacing the stock TeamClaude dashboard (rare)

Find it: `ss -tlnp | grep -E ':3456|:8787'` from the host.

### Admin recovery (offline token mint)

When the dashboard login screen accepts username/password but the password is forgotten and `DASHBOARD_PASSWORD` (Basic auth) is unset or unknown, recover by minting an admin session token from the dashboard's own `data/` directory. No restart required.

**Prerequisites:** read access to the dashboard's data directory (the project's `./data/` or whatever mount serves the running container's `/data`).

**Token scheme** (from `lib/auth.js`):

```
fingerprint = SHA-256(user.hash).digest('base64url').slice(0, 16)
signature  = HMAC-SHA256(secret, `${name}|${exp}|${fingerprint}`).digest('base64url')
token      = base64url(name) + "." + exp + "." + signature
```

Where `name` is the account name (usually `liam`), `exp` = `Date.now() + <window_ms>`, `secret` is the 43-byte value from `data/secret`, and `user.hash` is from `data/users.json`.

**Procedure:**

1. Locate the running dashboard's data dir — if deployed as a compose service, matches are in `docker inspect CONTAINER --format '{{json .Mounts}}'` (look for `/data` mount source)
2. Read `data/secret` (session signing key, mode 0600) and `data/users.json` (user list with password hashes)
3. Mint a 5-minute admin token using Node:
```js
const {createHash,createHmac}=require("crypto");
const fp=createHash("sha256").update(user.hash).digest("base64url").slice(0,16);
const exp=Date.now()+300000;
const sig=createHmac("sha256",secret).update(name+"|"+exp+"|"+fp).digest("base64url");
console.log(Buffer.from(name).toString("base64url")+"."+exp+"."+sig);
```
4. POST the reset with the minted cookie:
```bash
curl -sS -H "Cookie: tc_session=<TOKEN>" \
  -H "Content-Type: application/json" \
  --data '{"action":"reset","name":"<user>","password":"<NEWPW>"}' \
  http://127.0.0.1:<PORT>/api/accounts
```
   Expect `{"ok":true,"users":[...]}`
5. Verify by signing in (new PW, no cookie):
```bash
curl -sS -H "Content-Type: application/json" \
  --data '{"name":"<user>","password":"<NEWPW>"}' \
  http://127.0.0.1:<PORT>/api/session
```
   Expect `{"ok":true,"user":{"name":"liam","role":"admin",...}}`

**Pitfalls:**
- **Wrong data directory:** If the minted token gets a 401, the running container uses a different data dir than the project's `./data/`. Find the live mount: `docker inspect CONTAINER --format '{{json .Mounts}}' | python3 -m json.tool` — look for the source of `/data`.
- **DASHBOARD_PASSWORD empty:** The compose line `DASHBOARD_PASSWORD: "${DASHBOARD_PASSWORD:-}"` passes nothing when the env var is unset at stack start. The server then rejects Basic auth entirely (requester() returns null for Basic). Cookie-based sessions still work — recover via token mint above.
- **Reset kills the token:** The token's fingerprint derives from `user.hash`. After a successful reset the hash changes, so the minted cookie self-expires. Always verify with a fresh sign-in.
- **Directory spelling:** The project directory is `teamclaude-dashbaord` (missing the second 'o' in 'dashboard'). Searches, tab-completion, and scp paths need the exact spelling.

## Pitfalls

- **TeamClaude is an npm global package (`@karpeleslab/teamclaude`), not a Debian package.** The binary is at `~/.npm-global/bin/teamclaude`. Don't look for it with apt.
- **The proxy runs in Liam's interactive session, not as a systemd service.** If the proxy restarts (e.g. SSH disconnect), it needs to be started again: `teamclaude server` — but verify port state first (`ss -tlnp | grep 3456`), it may survive if started in a tmux/screen session.
- **Codex config uses TOML, not YAML or JSON.** The `[model_providers]` section has a `teamclaude` subsection with `base_url`. Read with a parser that handles `[section]` headers and `key = "value"` lines.
- **The proxy API key is a secret; don't paste it into terminal commands visible in process listings.** Use `x-api-key` header in curl, not `?api_key=` in the URL. Never include the key in monitoring dashboard HTML/JS (the dashboard page already doesn't need it since it runs on localhost).
- **Dashboard login page is NOT bypassed by x-api-key (when non-stock auth is present).** If a non-stock wrapper has added username/password auth to `/teamclaude/dashboard`, the proxy API key (`x-api-key`) does not bypass it — the key authenticates operational endpoints (`/status`, `/quota`) only. The dashboard login gate is controlled by whichever layer injected it, not by TeamClaude itself.

**Stock dashboard DOES send x-api-key — the non-stock login gate is different.** The stock TeamClaude dashboard served from port 3456 is same-origin; its JS prompts for the proxy API key on 401 and sends it as `x-api-key: tc-...` on every subsequent `fetch()` to `/status`, `/quota`, etc. This works because same-origin `fetch()` permits custom headers. If a non-stock auth layer also vets the dashboard HTML page itself (directing users to a username/password form at a different port), that is a SEPARATE gate and NOT bypassed by the proxy API key. To identify which is in play: `ss -tlnp | grep 3456` shows the process serving the page. A Node process = stock TeamClaude (prompt-for-key). Something else = non-stock wrapper.
- **Proxy backend accounts ≠ dashboard admin login.** The OAuth accounts in `teamclaude.json` are upstream provider tokens (Claude Max, Codex). The dashboard admin credentials (if non-stock auth is present) are a separate system — not documented in upstream TeamClaude, not stored in teamclaude.json/state.json. When the user asks about "the password" or "resetting a password", first determine which system they mean: (a) a pool account's OAuth token — re-auth via `teamclaude login`/remove-and-re-add; (b) the dashboard admin login — needs terminal access to identify the fronting layer via `ss -tlnp | grep 3456` and `curl -s localhost:3456/teamclaude/dashboard | head -50`.

## Related

- [service-reachability-diagnostics](./service-reachability-diagnostics/SKILL.md) — when the proxy port 3456 is unreachable from outside and you need to diagnose the network layer.
- [headless-cli-daemon-setup](./headless-cli-daemon-setup/SKILL.md) — for running the proxy as a systemd user service for persistence across logins.
