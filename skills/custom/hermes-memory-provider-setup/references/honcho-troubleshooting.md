# Honcho Troubleshooting: "Honcho session could not be initialized"

## Root causes (most common first)

### 1. `honcho-ai` package not installed in the agent runtime venv

The Honcho plugin registers tools at module load using `TYPE_CHECKING` imports, so the plugin loads successfully even when `honcho-ai` is absent. The actual `from honcho import Honcho` import fails at session init, caught by a generic exception handler that returns the opaque "Honcho session could not be initialized" error — hiding the real `ModuleNotFoundError`.

**This is the most common root cause in containerized deployments** where the venv is rebuilt from scratch.

#### Diagnostic

Identify the actual Python environment the agent runs in, NOT the executor's venv:

```bash
# Find the webui/gateway process
ps aux | grep -E "python.*(server|api_server|hermes)" | grep -v grep

# If inside a container, find PID 1's environment
cat /proc/1/environ | tr '\0' '\n' | grep VIRTUAL_ENV

# Check if honcho-ai is installed there
/app/venv/bin/python3 -c "from honcho import Honcho; print('OK')"
```

If that fails with `ModuleNotFoundError: No module named 'honcho'`, the package is missing.

#### Fix

```bash
# Find the pinned version in the Hermes source first (hermes-agent-src/pyproject.toml)
grep -rn "honcho-ai==" /app/hermes-agent-src/pyproject.toml | head -1
# Expected: version 2.2.0

# Install into the agent's venv
/app/venv/bin/pip install honcho-ai==2.2.0

# Verify
/app/venv/bin/python3 -c "from honcho import Honcho; print('OK')"
```

**No restart needed** — the error happens per-session init, so the next new session picks up the package.

#### Pitfall: venv is ephemeral in containerized deployments

The `/app/venv/` directory inside a Docker container does not survive an image rebuild (`docker compose build` or full recreate from a new image). Any pip-installed package is wiped. Durable solutions:

1. **Image-level** — add the pip install to the Dockerfile so it's baked into every image build
2. **Init-script** — add a post-install step to `docker_init.bash` that runs `pip install honcho-ai==2.2.0` at container start (survives restart, not full image rebuild)
3. **Watchdog** — a cron job that detects the missing package and re-installs it
4. **Ad-hoc** — re-run the pip install after any rebuild

### 2. Gateway vs webui: finding the right logs

When the error fires, the real exception is logged via `logger.warning()` — never returned to the tool caller. Where to find it:

| Deployment | Log location |
|---|---|
| **Webui container** (port 8787) | `docker logs hermes-webui-hermes-webui-1 | grep -i honcho` |
| **Gateway process** (API Server) | Gateway agent log files — check `get_hermes_home()/logs/agent.log` or process stderr |
| **Dashboard service** (port 9119) | `journalctl --user -u hermes-dashboard.service | grep -i honcho` |

If you're INSIDE the webui container with docker.sock mounted:

```bash
docker logs hermes-webui-hermes-webui-1 2>&1 | grep -i honcho | tail -10
```

If you're inside the webui container **without** docker.sock, check `cat /proc/1/cmdline` — PID 1 is the init script, the server is a child process. Try:

```bash
cat /proc/1/environ | tr '\0' '\n' | grep -i log
```

### 3. Honcho-ai installed but metadata (dist-info) missing

The SDK can import fine (`from honcho import Honcho` succeeds) but `_detect_version()` calls `importlib.metadata.version('honcho-ai')` which raises `PackageNotFoundError` when the package has no `.dist-info` directory. This happens when the SDK was copied or linked into place without a proper `pip install` — e.g., a venv restored from a tarball, or a git-worktree install.

The failing version detection can break session init unpredictably — SDK code paths gated on `__version__` may silently default to incompatible behavior.

#### Diagnostic

```bash
# SDK loads (OK) but metadata fails (problem)
/app/venv/bin/python3 -c "
from honcho import Honcho, __version__
print('SDK loads, version:', __version__)
"

# Also check directly:
/app/venv/bin/python3 -c "import importlib.metadata as m; print(m.version('honcho-ai'))"
```

The first may succeed but print no version; the second raises `PackageNotFoundError` = metadata is missing.

#### Fix

```bash
pip install --force-reinstall honcho-ai==<pinned-version>
```

Pinned version: check `/app/hermes-agent-src/pyproject.toml` or `grep honcho-ai /app/hermes-agent-src/requirements.txt`.

#### Pitfall: import check ≠ metadata check

`from honcho import Honcho` can succeed when `importlib.metadata.version('honcho-ai')` fails — the two tests verify different things. Always check BOTH when the server logs show "version detection failed". In the webui deployment, the runtime venv is at `/home/liam/.hermes/hermes-agent/venv/` — substitute that for `/app/venv` in all commands.

### 4. Server API version mismatch

Even with `honcho-ai` installed, the client library may speak an incompatible API version. The Honcho server at `http://<host>:8000` serves a **v3 API** (FastAPI, docs at `/docs`). The client library may expect v2. If the server responds fine (`/health → 200`) but the SDK fails on session creation, upgrade the client:

```bash
/app/venv/bin/pip install -U honcho-ai
```

#### Diagnostic — check which API version the server actually speaks

Use the OpenAPI spec to definitively determine the server's API version and available path prefixes:

```bash
# Dump the full path list to see whether it's /v1, /v2, or /v3
curl -s "http://<host>:8000/openapi.json" | python3 -c "
import json,sys
d=json.load(sys.stdin)
print('Host version:', d['info'].get('version'))
for p in sorted(d['paths'])[:10]: print(p)
"
```

If paths start with `/v3/...`, the server is on the v3 API. If `/v1/...`, it's an older server that the v3 SDK cannot talk to.

Also check which API version the installed SDK actually sends:

```bash
grep -rn "v1/\|v3/" /app/venv/lib/python*/site-packages/honcho/*.py | head -10
```

If the SDK sends `/v1/...` but the server only serves `/v3/...`, the SDK needs upgrading (or the server needs downgrading).

### 5. Workspace does not exist on server

The plugin creates a session against a workspace named in `honcho.json`. If that workspace has never been created on the server, session creation fails. Verify:

```bash
# Direct API check — does the workspace exist?
curl -s "http://<host>:8000/workspaces" | python3 -m json.tool | grep -i <workspace-name>

# Quick probe: create a one-off session on the server to verify connectivity
curl -s -X POST "http://<host>:8000/workspaces/<workspace-name>/sessions" \
  -H "Content-Type: application/json" \
  -d '{"session_id":"probe-session"}'
```

If this works but the plugin still fails, the issue is client-side (root causes 1 or 3 above).

## Diagnosis flow (ordered)

1. **Is the Honcho server alive?** `curl -s -o /dev/null -w "%{http_code}" http://<host>:8000/health` — expect 200. (Root 404 on v3 FastAPI is still alive — use `/health` specifically)
2. **What API version does the server speak?** Check the OpenAPI spec for exact version and path prefix:
   ```bash
   curl -s "http://<host>:8000/openapi.json" | python3 -c "
   import json,sys; d=json.load(sys.stdin)
   print('server version:', d['info'].get('version'))
   [print(p) for p in sorted(d['paths'])[:5]]
   "
   ```
   Paths starting with `/v3/...` = v3 server. `/v1/...` = old server needs upgrading (or pin the SDK to a matching version).
3. **Is `honcho-ai` loadable in the agent's venv?** Check both import AND metadata:
   ```bash
   # Find the correct venv — webui deployment uses /home/liam/.hermes/hermes-agent/venv
   # Containerized deployment uses /app/venv
   VENV="/home/liam/.hermes/hermes-agent/venv"
   [ -d "$VENV" ] || VENV="/app/venv"
   $VENV/bin/python3 -c "from honcho import Honcho; print('import OK')"
   $VENV/bin/python3 -c "import importlib.metadata as m; print(m.version('honcho-ai'))"
   ```
   If import fails → package not installed (root cause #1). If import succeeds but metadata raises `PackageNotFoundError` → broken dist-info (root cause #3) — `pip install --force-reinstall honcho-ai`.
4. **Is the workspace correct?** Check the profile's `honcho.json` for `workspace`, `baseUrl`, and unique workspace name per profile.
5. **Does the workspace exist on the server?** `curl -s "http://<host>:8000/v3/workspaces/<workspace>"` — expect 200. 404 means the workspace needs creating.
6. **What does the log say?** The log contains the real exception:
   ```bash
   # Webui container (docker.sock mounted)
   docker logs hermes-webui-hermes-webui-1 2>&1 | grep -i honcho | tail -15
   # Gateway host (non-containerized)
   grep -i honcho /home/liam/.hermes/hermes-agent/logs/agent.log 2>/dev/null | tail -15
   # Dashboard service
   journalctl --user -u hermes-dashboard.service | grep -i honcho | tail -15
   ```
   The log line is the single most informative diagnostic source — it names the real exception hidden by the generic "could not be initialized" message.

## Verification after fix

```bash
# Start a new session and check: the honcho tools should work
hermes -p <profile> honcho status
#
# Or via Python in the agent venv:
/app/venv/bin/python3 -c "
from honcho import Honcho
h = Honcho(base_url='http://<host>:8000')
print('workspaces:', h.get_workspaces())
"
```
