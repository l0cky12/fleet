# Dashboard vs Serve — Port Conflict Troubleshooting

When the browser hits `http://localhost:9119` and returns `{"error":"Headless backend (hermes serve): web UI disabled — use 'hermes dashboard' for the browser UI."}`, it means `hermes serve` (headless API backend) is running on port 9119 instead of `hermes dashboard` (web admin UI).

## Root Cause

- `hermes serve` is a headless MCP/API backend — it responds with JSON only
- `hermes dashboard` is the web admin panel with HTML/CSS/JS
- Both can bind the same port (9119 is the default for dashboard)
- If `serve` starts first, `dashboard` finds the port taken

## Detection

```bash
# Check what's actually listening on the dashboard port
ss -tlnp | grep 9119
# Or
netstat -tlnp 2>/dev/null | grep 9119

# Check what PID that is
ps aux | grep <PID>

# Expected output for serve (wrong):
# python3 -m hermes_cli.main serve --port 9119

# Expected output for dashboard (right):
# python3 -m hermes_cli.main dashboard --port 9119
```

## Fix

### 1. Kill the wrong process

```bash
kill <PID>
# Verify port is free
ss -tlnp | grep 9119 || echo "port 9119 free"
```

### 2. Build the web UI (if dist doesn't exist)

The dashboard serves a built web app. If `dist/` or `web_dist/` is missing (or empty), build it:

```bash
cd /home/liam/.hermes/hermes-agent/web/
npm install
npm run build
```

Build output goes to `../hermes_cli/web_dist/`.

### 3. Start the dashboard

```bash
# With local pre-built dist
hermes dashboard --port 9119 --host 0.0.0.0 --skip-build

# Or let it build on first launch
hermes dashboard --port 9119 --host 0.0.0.0
```

### 4. Verify

```bash
curl -s http://localhost:9119/login | head -5
# Expected: <!doctype html><html lang="en"> ... (login page)
```

A 302 redirect to `/login` (not a JSON error) confirms the dashboard is serving HTML.

## npm Not Available Workaround

If `npm` is not on PATH but Node is installed:

```bash
# npm may exist under the Hermes install directory
node /home/liam/.hermes/node/lib/node_modules/npm/bin/npm-cli.js install
node /home/liam/.hermes/node/lib/node_modules/npm/bin/npm-cli.js run build
```

## Pitfalls

- **Don't use `--skip-build` without a dist directory** — the server starts but serves nothing (empty responses)
- **`hermes dashboard --status` may find the wrong process** — it reports any Hermes process on port 9119. Always cross-reference with `ps aux` to confirm it's actually `dashboard`, not `serve`
- **Don't `systemctl restart`** — the dashboard isn't a systemd service (unless you set one up). Just kill the PID and start fresh
- **`hermes serve --port 9119` and `hermes dashboard --port 9119` look identical in ps output** — check the command args. `serve` shows `-m hermes_cli.main serve`, `dashboard` shows `-m hermes_cli.main dashboard`