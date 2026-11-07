---
name: t3code-connect-troubleshooting
title: T3 Code remote environment/relay connectivity diagnostics
description: "Use when t3code relay offline (502) or headless service setup."
version: 1.3.0
author: hermes-orchestrator
license: MIT
metadata:
  hermes:
    tags: [devops, t3code, remote-access, relay, connectivity, debugging]
    related_skills: [service-reachability-diagnostics, coding-agent-provider-diagnostics, t3-code]
---

> **Related: [coding-agent-provider-diagnostics](../autonomous-ai-agents/coding-agent-provider-diagnostics/SKILL.md)** — if the provider panel shows "CLI installed but failed to run", "timed out", or "not found on PATH", this is a local binary discovery (PATH/env) issue, not a relay problem. That skill covers diagnosis and fix without restarting the service.

# T3 Code remote environment troubleshooting

## When to use

Use when the user reports: relay.t3.codes returns 502, "Relay environment health check reported offline", "Failed to connect. Reconnecting...", "Project '...' does not exist for command 'thread.create'", "Git could not authenticate with the remote" during worktree provisioning, or any remote environment that worked and then stopped. The t3 Connect relay proxies through a managed Cloudflare tunnel to the local t3 server process.

## Liam's standing workflow preference (applies to ALL infra changes)

- Liam runs infrastructure changes himself. Deliver copy-pasteable commands; do not install/restart services on his behalf.
- Start read-only discovery first before proposing anything.
- Get explicit approval for any state-changing action.

## The three most common failure modes

All three produce a relay 502 or "offline" status, but the fix differs. Diagnose in this order.

### 1. Stale tunnel drift (most common, repeats every ~2 days)

The managed cloudflared tunnel drifts to a dead ephemeral origin port while the t3 server remains healthy on a different port. The relay shows offline despite `t3 connect status` reporting all-green.

**Diagnosis check:**
```bash
systemctl --user status t3code.service   # shows active
ss -lntp | grep 3773                      # server on correct port
t3 connect status                          # reports all-green but relay is 502
```

**Fix:**
```bash
systemctl --user restart t3code.service
```
Wait 15s, then verify:
```bash
curl -s -o /dev/null -w '%{http_code}\n' https://relay.t3.codes/v1/environments/<environment-id>/connect
```
200 or a 4xx with auth body = relay reachable. Still 502 → move to #2.

### 2. T3CODE_HOST bound to non-loopback (silent outage)

If `T3CODE_HOST` was set to any non-loopback IP — LAN (e.g. `192.168.0.80`), Tailscale (`100.x.x.x`), or VPN — the server binds only that address. The managed tunnel always dials `http://127.0.0.1:3773` → connection refused → relay marks environment offline. `t3 connect status` shows no error.

**Diagnosis:**
```bash
systemctl --user cat t3code.service | grep T3CODE_HOST
```
If set to any non-loopback address other than `0.0.0.0`, it triggers this.

**Confirm server-side — check the cloudflared tunnel log for the actual connection error:**
```bash
grep -a 'Unable to reach the origin' /home/liam/.t3/userdata/logs/boot-service.log | tail -3
```
If you see `dial tcp 127.0.0.1:3773: connect: connection refused`, the tunnel is trying localhost but the server isn't there — confirms the bind mismatch.

**Fix:**

**If no drop-in exists yet (new setup):**
```bash
mkdir -p ~/.config/systemd/user/t3code.service.d
printf '[Service]\nEnvironment=T3CODE_HOST=0.0.0.0\n' > ~/.config/systemd/user/t3code.service.d/host.conf
```

**If a drop-in already pins a specific IP (edit in place):**
```bash
cp ~/.config/systemd/user/t3code.service.d/host.conf ~/.config/systemd/user/t3code.service.d/host.conf.bak
sed -i 's/^Environment=T3CODE_HOST=.*/Environment=T3CODE_HOST=0.0.0.0/' ~/.config/systemd/user/t3code.service.d/host.conf
```

**Apply and verify:**
```bash
systemctl --user daemon-reload
systemctl --user restart t3code.service
# Verify service is active and responds on both localhost and the original IP
sleep 5
curl -s -o /dev/null -w 'lo: %{http_code} ' http://127.0.0.1:3773/
curl -s -o /dev/null -w 'ext: %{http_code}\n' http://<original-ip>:3773/
# Wait for cloudflared to reconnect, then check tunnel errors stopped
sleep 15
grep -a 'Unable to reach the origin' /home/liam/.t3/userdata/logs/boot-service.log | tail -1
# Should show a pre-fix timestamp; new tunnel errors should be absent
```

`0.0.0.0` binds all interfaces — loopback for the tunnel, LAN/Tailscale IP for local access. **Exposure note:** this makes t3 reachable on every interface (LAN, VPN, all Tailscale IPs), not just the pinned IP. The UI requires auth pairing, but on untrusted networks consider a firewall rule or revert to localhost-only with a forwarder.

### 3. Service needs update / version skew (new desktop, old server)

**Diagnosis:**
```bash
t3 service status        # says "needs an update or repair"
```

**Fix:**
```bash
npx t3@latest service update
systemctl --user restart t3code.service
```

### 4. Alternative: bypass relay entirely with Tailscale pairing

When the relay keeps failing or drift recurs too often, skip the managed tunnel entirely. t3 has built-in Tailscale serve support.

**Pair an existing server instance:**
```bash
npx t3@latest pair --tailscale
```
This runs `tailscale serve` to expose the local server at `https://<hostname>.tail<XXXX>.ts.net/` and prints a pairing URL. Open from any tailnet device — no relay, no public port exposure.

**Run the server with Tailscale serve from the start:**
```bash
npx t3 serve --tailscale-serve
```
Binds via tailscale serve directly. The pairing URL appears in the server output at `https://<hostname>.tail<XXXX>.ts.net/`. Pair once from any tailnet device and the environment is saved permanently.

**SSH tunnel fallback** (one-off pairing when tailscale serve isn't an option):
On the laptop/remote device:
```bash
ssh -N -L <local_port>:127.0.0.1:<server_port> liam@<t3-host>
```
Leave the SSH session open, then open `http://localhost:<local_port>/pair#token=<token>` in a browser on the laptop. The token is one-time — if pairing refuses, restart the t3 server on the host to mint a fresh one.

**Pitfall — foreground server binds loopback only:** Running `t3 serve` (without `--tailscale-serve`) prints a "Connection string" like `http://localhost:46227`. That address is reachable ONLY from the same machine. To pair from another device, you must either use `--tailscale-serve` or the SSH tunnel above. The server's relay path is separate and may also produce 502s.

## Client-side "Project does not exist" error

A separate failure triggered *after* the relay goes down: the client persists a composer draft against the offline environment, and retrying Ctrl+Enter re-sends the same dead project/thread ID. The resulting error looks like:
`Orchestration command invariant failed (thread.create): Project '...' does not exist for command 'thread.create'.`

Original cause is the relay being offline (fix above to restore connectivity). But the stuck draft keeps retrying even after the fix until cleared:

**Fix (in the desktop/webapp devtools console):**
```js
localStorage.removeItem('t3code:composer-drafts:v1');
```
Then fully quit and restart the app so it rebuilds state from the server socket snapshot.

## Thread invariant failures (stale read model)

A separate failure mode: a t3 server restart (update, tunnel drift fix, crash) can orphan threads that were created **before the restart** from the running server's in-memory read model, even though they persist correctly in the event store and projection tables.

**Symptom (server-side):**
```
Orchestration command invariant failed (thread.settle): Thread '<uuid>' does not exist for command 'thread.settle'.
```
This appears in the UI as an error toast every time you try to settle, archive, pin, or delete that specific thread. **All other threads settle fine.**

**Diagnosis:**

1. Confirm the thread exists in the event store and read model but the server can't find it:

```bash
python3 - <<'PYEOF'
import sqlite3
con = sqlite3.connect('file:/home/liam/.t3/userdata/state.sqlite?mode=ro', uri=True)
# Check event store (orchestration_events) for the thread id
rows = con.execute("""
  SELECT event_type, occurred_at FROM orchestration_events
  WHERE payload_json LIKE '%<thread-uuid>%' ORDER BY sequence
""").fetchall()
print('Thread events in store:', len(rows))
for r in rows: print(r)
# Check projection table (read model persistence)
tid = '<thread-uuid>'
r = con.execute("""
  SELECT thread_id, project_id, title, created_at, deleted_at
  FROM projection_threads WHERE thread_id = ?
""", (tid,)).fetchone()
print('Projection row:', r)
PYEOF
```

2. Verify settle works on OTHER threads (rules out a general invariant system break):

```sql
SELECT event_type, count(*) FROM orchestration_events
WHERE event_type LIKE '%settle%' GROUP BY event_type;
```

3. Check server start time vs thread creation time — the thread was created before the server last booted:

```bash
cat /home/liam/.t3/userdata/server-runtime.json | grep startedAt
# and the thread.created event's occurred_at from the query above
```

**Root cause:**

t3 Code is event-sourced. At startup, the server rebuilds its in-memory read model by replaying orchestration_events from state.sqlite. A pre-restart thread can be dropped during this rebuild — the event store and projection table both have the thread, but the live in-memory aggregate is never registered. Every command handler (`thread.settle`, `thread.archive`, `thread.delete`) calls `requireThread(readModel, threadId)` against the in-memory read model, which returns false → invariant failure.

**Fix:**

Restart the t3 service so the read model rebuilds from scratch:
```bash
systemctl --user restart t3code.service
```

**Cost:** this kills ALL running Claude agent sessions (they're children of the t3 service). No way around it — there is no UI workaround, API endpoint, or DB patch that re-registers a thread in the server's in-memory read model without a restart. Archive, pin, and delete all fail with the same requireThread invariant. The only alternative is to leave the orphaned thread alone — it's cosmetic; other threads work fine.

**Pitfalls:**

- **Do NOT write to state.sqlite while t3 is running.** t3 holds a WAL lock on the database. Read-only queries with `?mode=ro` are safe; writes will corrupt the event store. The t3 process will crash or produce phantom events if you write to the DB behind its back.
- **Unixtime in telemetry logs:** t3's `startTimeUnixNano` is in nanoseconds since epoch. Decode with `date -d @$(echo 1790949457000000000 | cut -c1-10)`. The last 9 digits are sub-second precision.
- **Same symptom, different cause from stale draft:** The "Project does not exist for command 'thread.create'" error (covered above) is a client-side stale draft from a relay outage. The thread.settle invariant is server-side read model drift from a restart. The distinction matters — clearing localStorage does not fix a missing read model.

## Stale duplicate server instances (silent port conflict)

Two t3 server processes sharing one `~/.t3` home on the same host can both bind port 3773 (on different IPs) and both write to the same `server.trace.ndjson`. The older instance takes `127.0.0.1:3773`; the newer service-managed instance takes the Tailscale or LAN IP. The client hits the correct server via its IP but:

- WAL lock is contested between two node processes writing state.sqlite
- Auth sessions and read models don't match across instances
- Server trace logs are interleaved from two unrelated processes
- UI loads HTML but hangs at a blank/indefinite spinner — RPC handlers stall or auth fails

**Diagnosis:**

```bash
# Detect multiple t3 listeners
ss -tlnp | grep 3773
# Shows two listeners: 127.0.0.1:3773 (PID A) and 100.100.x.x:3773 (PID B)

# Identify which instance is stale
ps -o pid,lstart,cmd -p <PID_A> <PID_B>

# The older one (earlier lstart) is the stale process — often a
# manually-started foreground `t3 serve --host 127.0.0.1` from an
# earlier session that was never killed when the systemd service started.
```

**Fix:** Kill the stale process (the one NOT managed by systemd):
```bash
kill <PID-of-older-instance>
```

Verify only the service-managed instance remains:
```bash
ss -tlnp | grep 3773    # should show one listener
```

No service restart needed — the service-managed instance keeps running. The UI loads normally on next browser refresh.

**Pitfalls:**

- **Kill the OLD server, not the current one.** The old server has the earlier `lstart` time and binds `127.0.0.1`. Double-check by grepping `/proc/<PID>/cmdline` for the version string (`strings /proc/<PID>/cmdline | grep t3`) and `--host` flags before killing.
- **A `kill` without `-9` suffices** — the node process exits on SIGTERM. Use `-9` only if SIGTERM fails after a few seconds.
- **Do NOT restart the service after killing** — the healthy instance is already running. Restarting would kill all live Claude agent sessions for no benefit.

## Background service + Tailscale Serve (permanent headless setup)

For a server that must stay reachable with no login session: install the systemd user unit, then expose it through a static Tailscale Serve HTTPS mapping. The server binds `127.0.0.1:3773`; tailscale is the only public door — no relay dependency, no expired tunnels.

### One-time setup (run on the host machine)

```bash
# Install the systemd user unit
npx t3@latest service install

# Let it survive logout and run at boot
sudo loginctl enable-linger $USER

# Grant this user tailscale serve permission (one-time)
sudo tailscale set --operator=$USER

# Create a persistent HTTPS mapping: <hostname>.tail<XXXX>.ts.net -> 127.0.0.1:3773
tailscale serve --bg http://127.0.0.1:3773

# Verify
systemctl --user status t3code.service
tailscale serve status
```

Pair the environment from the desktop app using the URL from `tailscale serve status`. The mapping survives reboots and `t3 service update`.

### Updating
```bash
npx t3@latest service update
systemctl --user restart t3code.service
```

### Logs
```bash
tail -f ~/.t3/userdata/logs/boot-service.log
```

## Verification checklist

1. `systemctl --user is-active t3code.service` — active
2. `ss -lntp | grep 3773` — server listening
3. `npx t3 thread list --limit 5` — threads readable via local CLI (no MCP token needed). Use `npx t3 thread show <id>` to inspect a specific thread's content read-only.
4. From a different machine: `curl -s -o /dev/null -w '%{http_code}' https://relay.t3.codes/v1/environments/<id>/connect` — 200-level
5. Client app shows environment online in Settings → Connections
6. For tailscale-serve setups: `tailscale serve status` shows the HTTPS URL and the backend is reachable from another tailnet device

## Workflow: following an inherited t3code thread

When the user hands you a previous t3code chat (by thread ID, paste, or project) and asks you to execute it: do exactly what that chat says and nothing more. No added context from other conversations, no improvisation on ambiguous instructions — follow literally. This is strict-follower mode for inherited t3code work: the chat is the spec, not a starting point for your own judgment.

For thread read-back, project discovery, and dispatch commands, use the dedicated **[t3-code](../autonomous-ai-agents/t3-code/SKILL.md)** skill (autonomous-ai-agents) — it covers the full healthy-state lifecycle: project discovery, thread start/show/send, `--wait` patterns, and pitfalls. This troubleshooting skill covers only service repair and connectivity.

## First-aid: fastest path when the user just wants it working now

```bash
# Check if service is running at all
systemctl --user is-active t3code.service && echo "ALIVE" || echo "DEAD"

# If alive: restart — fixes 80% of cases (stale tunnel drift)
systemctl --user restart t3code.service

# Still broken: check host binding
systemctl --user cat t3code.service 2>/dev/null | grep T3CODE_HOST

# Check if the server actually needs an update
t3 service status 2>/dev/null
```

## Git authentication failures during worktree provisioning

**Symptom:** `Workspace preparation failed during provision worktree: Git command failed in GitVcsDriver.fetchRemote (<cwd>): Git could not authenticate with the remote.`

t3's git subprocess authenticates through the `gh` credential helper (`credential.https://github.com.helper`). The auth identity is whatever GitHub account `gh auth status` shows as active.

**Diagnosis:**

```bash
gh auth status                          # which account is active
GIT_TERMINAL_PROMPT=0 git ls-remote https://github.com/<owner>/<repo> HEAD
ssh -T git@github.com
ls -d /home/liam/Projects/<repo>
```

**Root causes (order by likelihood):**

1. **Wrong gh account is active** — switch to the repo owner: `gh auth switch -u <owner>`. A private repo can only be fetched by its owner or collaborators.
2. **Token expired or missing `repo` scope** — refresh: `gh auth refresh -h github.com -s repo`.
3. **SSH key belongs to a different account** — SSH authenticates the account, not the repo. The key in `~/.ssh/github` must match the repo-owning account.
4. **Repo not cloned or not registered in t3** — t3 needs a local clone *and* a `npx t3 project add` entry.

**Pitfalls:**

- `credential.https://github.com.helper` resets the credential chain for github.com. Global `credential.helper=store` is ignored for github.com — `gh` is the only credential path. If `gh` is unavailable, git cannot authenticate (GIT_TERMINAL_PROMPT=0 blocks prompts).
- `gh auth status` may show multiple accounts; only the one marked "Active account: true" is active. The helper never falls through to a second account.
- A service restart does not fix an auth mismatch. Fix the gh account and retry the thread directly.
- The same mismatch that blocks worktree provisioning also blocks PR creation — switching to the owner account fixes both.

## Pitfalls

- `gh` must be authenticated for t3's automatic PR lookup. The "thread branch pull request lookup failed" WARN is harmless (threads still work) but noisy. Fix: run `gh auth login` in the repo directory.
- Never retry Ctrl+Enter in a loop — each retry persists a stale draft that must be manually cleared later.
- A restart is the canonical fix for tunnel drift, not a hail mary. The bug recurs roughly every 48h of uptime.
- Tailscale pairing (section 4 above) bypasses the relay entirely — use it when drift recurs too often.
- A foreground `t3 serve` (without `--tailscale-serve`) binds loopback only (localhost:<random-port>). Unreachable from other machines — must use `--tailscale-serve` or an SSH tunnel to pair.
- System date/time mismatch between client and environment host can also cause relay auth failures — check with `timedatectl` if other fixes fail.
- `t3 service install` fails with `BootServiceDowngradeRefusedError` when the global CLI (`npm i -g t3`) is older than the installed runtime. Fix: `npx t3@<matching-version> service install` or `npm i -g t3@latest` then rerun the command.
- Never leave two t3 servers sharing one `~/.t3` home. A foreground `t3 serve` + the background service (or two foreground servers) fight over port 3773 and repoint each other's Tailscale Serve mapping, logging every client out. Keep only one.