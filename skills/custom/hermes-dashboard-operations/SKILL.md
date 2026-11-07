---
name: hermes-dashboard-operations
description: "Use when operating the native Hermes web dashboard."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [hermes, dashboard, systemd, profiles, web-ui, troubleshooting]
    related_skills: [hermes-agent, system-diagnostics]
---

# Native Hermes Dashboard Operations

Use this skill for the **native, non-Docker** `hermes dashboard` browser surface: service diagnosis, profile-switcher visibility, lifecycle repair, and HTTP verification. It does not apply to third-party Docker WebUIs; establish the requested surface before taking any action.

## Safety and scope

- Treat `hermes dashboard` and `hermes serve` as distinct surfaces even though they share backend code. `serve` is headless and must not replace the browser dashboard service.
- Do not infer Docker scope from a repository name or current working directory. If the user specifies native/non-Docker, do not inspect, restart, or alter Docker containers.
- Read official current CLI help/docs and inspect the live unit/process before changing a service.
- Never expose `.env`, token, cookie, or password values. A 401 from a protected endpoint is expected evidence that authentication is still enforced, not a reason to weaken the gate.
- Use `hermes config set` for Hermes YAML settings. A systemd unit override is service configuration, not Hermes config YAML.

## Native dashboard profile-visibility workflow

### 1. Identify the actual service and surface (read-only)

Inspect, rather than assuming, the systemd unit, listener, and command line:

```bash
systemctl --user list-units --type=service --all 'hermes*' --no-legend
systemctl --user cat hermes-dashboard.service
systemctl --user show hermes-dashboard.service -p MainPID -p ExecStart -p Environment --no-pager
ss -ltnp | grep -E ':9119\b' || true
ps -p "$(systemctl --user show hermes-dashboard.service -p MainPID --value)" -o pid=,args=
hermes dashboard --help
```

The unit name is not authoritative: inspect `ExecStart` and the live process. A unit called `hermes-dashboard.service` can mistakenly run `hermes serve`.

### 2. Prove the machine profile root and enumerate valid profiles

A unified dashboard must run against the machine Hermes root—not a profile-scoped `$HERMES_HOME`. Inspect only safe environment keys from `/proc/<pid>/environ` (for example `HOME`, `HERMES_HOME`, `HERMES_SERVE_HEADLESS`), then enumerate with the same root:

```bash
HERMES_HOME=/path/to/machine/.hermes hermes profile list
HERMES_HOME=/path/to/machine/.hermes python3 - <<'PY'
from hermes_cli.profiles import list_profiles
print([p.name for p in list_profiles()])
PY
```

The expected layout is `<machine-root>/profiles/<name>/`. Valid named profile directories must have safe profile IDs; `list_profiles()` is the authoritative dashboard discovery function.

See `references/native-profile-discovery.md` for the source-level relationships and an auth-safe endpoint verification pattern.

### 3. Diagnose common causes

| Finding | Meaning | Minimal remedy |
|---|---|---|
| Process command contains `serve` or `HERMES_SERVE_HEADLESS=1` | Headless backend is active; it does not serve the browser SPA/profile switcher. | Correct the native service to run `hermes dashboard`. |
| Runtime `HERMES_HOME` is a profile directory or unrelated custom root | `list_profiles()` scans the wrong `<root>/profiles`, so profiles are absent. | Set the native service's `HERMES_HOME` to the machine root. |
| Dashboard unit crash-loops with "Refusing to start: this host is already served by PID X" | A competing dashboard backend (different systemd unit or port) already owns the single-host Hermes dashboard slot. | Identify the competing unit (ss + systemctl), stop + disable it, restart the target unit. |
| `/api/profiles` returns 401 | Dashboard auth is functioning. | Authenticate normally; do not bypass or modify auth to test enumeration. |

### 4. Apply the minimal systemd override

Only after steps 1–3 identify the native unit, add a drop-in instead of changing vendor or existing unit files. Substitute the verified machine root, host, port, and launcher path. Preserve existing networking/auth settings unless they are part of the fault.

```ini
# ~/.config/systemd/user/hermes-dashboard.service.d/10-native-web-dashboard.conf
[Service]
Environment=HERMES_HOME=/path/to/machine/.hermes
ExecStart=
ExecStart=/path/to/hermes dashboard --host <verified-host> --port <verified-port> --skip-build --no-open
```

Then reload and restart **only** that unit:

```bash
systemctl --user daemon-reload
systemctl --user restart hermes-dashboard.service
systemctl --user is-active hermes-dashboard.service
```

`--skip-build` is appropriate only after verifying that the native Hermes installation has a usable `hermes_cli/web_dist/index.html`; otherwise omit it and allow the dashboard to build.

### 5. Verify live service plus profile enumeration

```bash
curl -sS --max-time 10 http://127.0.0.1:<port>/api/health
curl -sS -o /dev/null -w '%{http_code} %{content_type}\n' --max-time 10 http://127.0.0.1:<port>/login
HERMES_HOME=/path/to/machine/.hermes hermes profile list
```

Expected evidence:

- the service is active and its process command includes `dashboard`, not `serve`;
- the requested listener is owned by that service PID;
- `/api/health` returns HTTP 200;
- `/login` returns browser HTML; and
- profile enumeration from the service's machine root contains `default` plus every valid named profile.

For an authenticated API test, `GET /api/profiles` must return the same names. Without credentials, record its expected 401 and validate discovery through `list_profiles()` or the endpoint handler in the dashboard runtime context—never alter the auth configuration merely to test it.

## Multi-instance deployment

Run a second dashboard instance on a different port when the user needs separate bound addresses, port-specific firewall rules, or a dedicated surface for a second audience (e.g. internal LAN vs reverse-proxy).

### When to create a second instance

- A previous second instance disappeared (port no longer listening, process gone).
- The primary instance is sufficient but the user wants a distinct bind (different IP, port, or `--host`).
- Migration or reconfiguration removed the second instance. Do not re-use the primary instance's port.

### Workflow

**1. Create a distinct systemd user unit**

Name it descriptively with the port, e.g. `hermes-dashboard-9120.service`. Do NOT modify or override the existing unit. The primary and secondary units are independent.

```ini
# ~/.config/systemd/user/hermes-dashboard-9120.service
[Unit]
Description=Hermes Dashboard Web UI (port 9120)
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
WorkingDirectory=/home/liam
Environment=HERMES_HOME=/home/liam/.hermes
Environment=PYTHONUNBUFFERED=1
ExecStart=/home/liam/.local/bin/hermes dashboard --host 0.0.0.0 --port 9120 --skip-build --no-open
Restart=always
RestartSec=5

[Install]
WantedBy=default.target
```

Key choices:
- `--port 9120` (must differ from the primary).
- `--host 0.0.0.0` (LAN-accessible; use `127.0.0.1` for loopback-only).
- `--skip-build` only after confirming `hermes_cli/web_dist/index.html` exists; otherwise omit.
- `HERMES_HOME` must be the machine root (not profile-scoped) for profile-switcher discovery.
- Keep `Type=simple` and `Restart=always` to match the primary pattern.

**2. Enable and start, then verify**

```bash
systemctl --user daemon-reload
systemctl --user enable --now hermes-dashboard-9120.service
sleep 3
systemctl --user is-active hermes-dashboard-9120.service
ss -ltnp | grep 9120
```

The process owner of port 9120 must be `hermes`, not a stale process.

**3. Verify the kanban board path serves**

```bash
# redirect to /login is expected when unauthenticated
curl -sS -o /dev/null -w '%{http_code} %{redirect_url}\n' --max-time 5 http://127.0.0.1:9120/kanban
# should yield 302 -> /login?next=%2Fkanban
# LAN access via raw IP
curl -sS -o /dev/null -w '%{http_code}\n' --max-time 5 http://<lan-ip>:9120/kanban
```

A 200 here instead of a redirect means the kanban endpoint is serving directly (not behind auth on that instance) — a design choice, not an error.

### Pitfalls specific to multi-instance

- The second instance shares the same `$HERMES_HOME` as the primary: any authentication/login against one applies to the other (same cookie jar, same session backend). Separate auth boundaries require separate `HERMES_HOME` roots and service user contexts.
- Do NOT add `After=` or `Requires=` pointing at the primary dashboard unit. The instances are independent. If one fails, the other stays up.
- Do not copy the primary unit's drop-in directory. A second unit gets its own full unit file, not a drop-in of the primary.
- Both instances write to the same `hermes dashboard --status` process match. Use `ss -ltnp | grep <port>` for definitive listener-to-PID mapping.
- Port conflicts (`Address already in use`) mean either the port is already bound (double-check `ss`) or a previous unit file was left on disk but masked.

## Password/credential update

After changing `dashboard.basic_auth.password_hash` (or adding a new password), the scrypt hash must be generated with the auth plugin's own helper — it is specific to Hermes, not a generic scrypt tool. The hash must be applied to **both** the operating profile's config AND the machine-root config.yaml (`~/.hermes/config.yaml` if that's what the dashboard reads), because the dashboard service reads the machine root, not a profile-scoped config.

```bash
# Generate hash from the hermes-agent venv (same python that runs Hermes)
/home/liam/.hermes/hermes-agent/venv/bin/python3 -c '
from hermes_cli.auth.plugins.hash_password import hash_password
print(hash_password("your-password-here"))
'
# Then edit both configs:
#   1. ~/.hermes/config.yaml  (machine root — what the dashboard reads)
#   2. ~/.hermes/profiles/<name>/home/config.yaml  (profile-scoped)
# Set dashboard.basic_auth.password_hash to the hash output
# Set dashboard.basic_auth.username
```

After applying to config, restart the service for the change to take effect.

## Diagnostic: service crashes with status 127 (command not found)

Status 127 from a systemd service means the shell/exec could not find the binary. The most common cause: the `ExecStart` references a path that does not exist on the host running the unit (e.g., a container-only binary path in a shim script, or a missing symlink target).

```bash
# 1. Confirm status 127
systemctl --user status <unit> --no-pager | head -15
# 2. Find the ExecStart path
systemctl --user cat <unit> | grep ExecStart
# 3. Test the actual binary
#    - If it's a shell shim (.hermes/bin/hermes), read the shim's exec line
head -2 /path/to/shim | grep exec
#    - Does the exec'd binary exist on THIS host?
file /path/in/exec/line
#    - If not, the shim was generated for a different environment (container, CI)
#      and needs to be pointed at an interpreter available on this host
```

Once the exec path is fixed, restart: `systemctl --user restart <unit>`.

## Diagnostic: multiple dashboard backend conflict (one-backend-per-host rule)

Hermes permits only one dashboard backend per host (same HERMES_HOME root). When a second dashboard unit starts, Hermes refuses with: "Refusing to start: this host is already served by PID X (port Y)." If both units have `Restart=always`, they fight forever — whichever starts first owns the slot and the other crash-loops, visible as a climbing restart counter in `systemctl status`.

### Identify the conflict

```bash
# 1. List all Hermes units — note restart counters
echo "=== all hermes* units ==="
systemctl --user list-units --type=service --all 'hermes*' --no-legend

echo "=== crash-loop check ==="
# High restart counter = losing in the fight
systemctl --user status hermes-dashboard.service --no-pager 2>&1 | grep -E 'restart counter|Active:'

echo "=== competing PID ==="
# Find the dashboard process by the syslog-refused PID, or scan all dashboard-implied ports
ss -ltnp | grep -E ':9119|:9120|:9121'
# The running PID's args tell you which unit
ps -p <PID> -o pid=,etime=,args=
```

### Resolve

Decide which backend should own the slot, then stop and **disable** the other so it does not re-claim on boot:

```bash
systemctl --user stop hermes-dashboard-<competing>.service
systemctl --user disable hermes-dashboard-<competing>.service
systemctl --user restart hermes-dashboard.service  # the one you want
```

Then verify:

```bash
sleep 5
ss -ltnp | grep <port>
curl -sS -o /dev/null -w '%{http_code}\n' --max-time 8 http://127.0.0.1:<port>/api/health
```

### Common conflict pairs

| Units competing | What they serve | Tradeoff if disabled |
|---|---|---|
| `hermes-dashboard.service` (0.0.0.0:9119, password auth) vs `hermes-dashboard-desktop.service` (127.0.0.1:9121, token auth) | 9119: browser/Tailscale access. 9121: Hermes Desktop app Providers view via SSH tunnel. | Disabling desktop breaks the Desktop app's Providers view. Disabling 9119 removes browser-accessible dashboard. |

## Pitfalls

- `hermes dashboard --status` may match unrelated process command lines; rely on the unit's `MainPID`, `ExecStart`, and `ss` owner PID.
- The sticky `active_profile` may cause a unified dashboard launch to re-exec with `-p default` and `--open-profile <active>`. This is normal: it preselects a profile while retaining machine-level discovery.
- Do not confuse a correct `HERMES_HOME` in an agent shell with the service process environment. Check the service PID directly.
- A service restart is not a Docker action and does not require touching a third-party WebUI.
