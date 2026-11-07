---
name: hermes-webui-deployment
description: "hermes-webui Docker container: deploy, restart, cache fix, image/vision support."
version: 1.3.0
author: Hermes orchestrator
platforms: [linux]
metadata:
  hermes:
    tags: [hermes-webui, docker, container, troubleshooting, deployment, vision, image, image_routing]
    related_skills: [hermes-agent]
---

# Hermes WebUI Deployment

Manages the `nesquena/hermes-webui` Docker container at `/home/liam/Resource/docker-container/hermes-webui/`. This is a **separate** project from the Hermes dashboard (`hermes-dashboard.service` on port 9119) — the WebUI runs on port 8787.

## Architecture

The Docker container installs Hermes agent from the **host's source tree** at runtime, not from a pinned image layer:

- Host `~/.hermes` is bind-mounted to `/home/hermeswebui/.hermes/` inside the container
- `docker_init.bash` searches for Hermes agent source at `/home/hermeswebui/.hermes/hermes-agent` (or `/opt/hermes` as fallback)
- Stages the agent source to writable `/tmp/hermes-agent-build` before a **non-editable** `uv pip install <source>[all]` (handles read-only mount constraints without leaving the runtime dependent on a temporary source directory)

## The Dependency Cache Problem

**This is the most common cause of issues.** The container caches its install with:

```
/app/venv/.deps_installed
```

If this file exists on startup, `docker_init.bash` **skips the entire dependency install** (including the staged Hermes Agent install) and goes straight to starting the server. This means:

- Updating Hermes on the host (`hermes update`, pip upgrade, git pull) has **zero effect** on a running container
- Even restarting the container (`docker compose restart`) won't help — the cache persists
- The WebUI shows: `"Hermes Agent was updated while Hermes WebUI was running"`

## Hermes-agent REQUIRES an editable install (do not revert it)

Upstream `hermes-agent` (0.20.x+) **blocks non-editable builds**: `uv pip install /path/to/agent-source` fails with `RuntimeError: Building wheels or sdists for hermes-agent is not supported ... use an editable install instead` (`uv pip install -e .`).

The install line in `docker_init.bash` **must stay `-e`**:

```bash
uv pip install -e "$_stage_src[all]" ...
```

The upstream `docker_init.bash` stages the agent source to a **persistent** path (`/app/hermes-agent-src`, not `/tmp`) and does **NOT** `rm -rf` it afterward — the editable install records that path in a `.pth` file and resolves imports through it at runtime. If the checkout is an older revision that stages to `/tmp/hermes-agent-build` and deletes it after a non-editable install, that combination is broken: the non-editable build is now rejected AND the editable `.pth` would point at deleted source. **Update the checkout to upstream** rather than hand-patching this — the fix (persistent `/app/hermes-agent-src` + `-e` + no delete) landed upstream and hand-editing the old script is error-prone.

## Fix: Stale Hermes Agent Version

```
# 1. Clear the dependency cache inside the container
docker exec hermes-webui-hermes-webui-1 rm -f /app/venv/.deps_installed

# 2. Restart the container — it will reinstall from the host's source
cd /home/liam/Resource/docker-container/hermes-webui && docker compose restart

# 3. Verify staged source matches host tree (source update landed)
md5sum /home/liam/.hermes/hermes-agent/pyproject.toml
docker exec hermes-webui-hermes-webui-1 md5sum /app/hermes-agent-src/pyproject.toml

# 4. Confirm the install phase completed without errors
docker logs hermes-webui-hermes-webui-1 2>&1 | grep -iE "hermes-agent==|ERROR|Failed" | tail -10
```

Expected log output on success:
```
Built hermes-agent @ file:///app/hermes-agent-src
 + hermes-agent==0.19.0 (from file:///app/hermes-agent-src)
```

If ERROR or Failed appears in the install phase logs, the install did not complete. The `.deps_installed` cache file may have been created despite the failure — clear it and restart again.

## Diagnostic: AIAgent Not Available — Hides Real ImportError

The WebUI catches `ImportError` from `from run_agent import AIAgent` and shows the generic "AIAgent not available — check sys.path" diagnostic. That diagnostic only checks module presence, not importability. When sys.path looks right but the error persists, reproduce the real error:

```bash
docker exec hermes-webui-hermes-webui-1 sh -c \
  "runuser -u hermeswebui -- /app/venv/bin/python -c 'from run_agent import AIAgent; print(\"IMPORT OK\")' 2>&1 | tail -10"
```

The caught ImportError surfaces as the real ModuleNotFoundError (e.g. `No module named 'dotenv'` or `No module named 'ruamel'`).

### Three root causes

1. **Stale agent version** (the `.deps_installed` cache — fix below)
2. **Wrong HERMES_HOME mount** (pin `HERMES_HOME=/home/liam/.hermes` — see dedicated section above)
3. **Broken pyproject dependency markers** — the hermes-agent pyproject may gate core deps behind `python_version >= '3.14'` markers. The WebUI container runs Python 3.12, so those deps never install. Check:

   ```bash
   grep "python_version >= .3.14." /app/hermes-agent-src/pyproject.toml | head -5
   ```

   If core deps (python-dotenv, ruamel.yaml) carry the marker, the source is in a mid-update or upstream regression state.

### Fix: broken pyproject dependency markers

- **Upstream path** (preferred): the agent's `hermes update` was incomplete. Complete it with `hermes pm doctor` or `hermes update` to restore proper dependency declarations. The telltale: host pyproject version shows `0.0.0` instead of a real version like `0.21.x`.
- **Bulk-fix script** (skip the whack-a-mole): use `scripts/resolve-marker-gated-deps.py` inside the container. It reads pyproject.toml, evaluates each dependency's marker with `python_version` overridden to 3.14, and bulk-installs the qualifying packages into the container venv:

  ```bash
  # Copy the script into the container and run it as the hermeswebui user
  docker exec hermes-webui-hermes-webui-1 sh -c \
    "runuser -u hermeswebui -- python" < /home/liam/.hermes/profiles/orchestrator/skills/devops/hermes-webui-deployment/scripts/resolve-marker-gated-deps.py
  ```

  A single run handles the entire import chain — no repeated install-test cycles. Run this first when diagnosing "AIAgent not available" after confirming pyproject carries the `python_version >= '3.14'` marker.

- **Fallback** (one at a time, when the bulk script cannot run — e.g. `packaging` module missing): install the missing packages individually, re-testing after each:

  ```bash
  docker exec hermes-webui-hermes-webui-1 sh -c \
    "runuser -u hermeswebui -- /app/venv/bin/python -m pip install -q <pkg>"
  docker exec hermes-webui-hermes-webui-1 sh -c \
    "runuser -u hermeswebui -- /app/venv/bin/python -c 'from run_agent import AIAgent; print(\"OK\")'"
  ```

  Each pip install reveals the next missing module in the import chain.

No container restart needed after pip install — the WebUI retries the agent import on each chat cycle.

## Pull Latest Upstream Source

Before recreating the container, update the checkout itself. The repo's
`docker-compose.yml` is **tracked** — any local customizations (port binds, extra
volumes, environment overrides) will block `git pull` with:

```
error: cannot pull with rebase: You have unstaged changes.
```

### Safe pull procedure

1. **Extract local edits to `docker-compose.override.yml`** before pulling. This file is in
   `.gitignore` and survives every pull conflict-free. Docker Compose auto-merges
   override on top of the tracked file — no reference in `docker-compose.yml` needed.

   The override file supports the same YAML structure as the tracked file under
   `services.hermes-webui:` — ports, volumes, environment, group_add, tmpfs, etc.:

   ```yaml
   services:
     hermes-webui:
       ports:
         - "8787:8787"
       volumes:
         - /home/liam:/home/liam
         - /home/liam/.codex:/home/hermeswebui/.codex
         - /home/liam/.claude:/home/hermeswebui/.claude
   ```

   If the file already exists (from previous customizations), add new entries to it
   rather than creating a second one.

2. **Revert the tracked file once customizations live in the override:**

   ```bash
   git restore docker-compose.yml
   ```

3. **Pull:**

   ```bash
   git pull
   ```

4. **Recreate the container** (see next section).

Future pulls stay clean because docker-compose.override.yml is ignored by git.
The override file lives at:
```
/home/liam/Resource/docker-container/hermes-webui/docker-compose.override.yml
```

## Full Rebuild (cleaner but slower)

If the container image itself needs updating (e.g., new system deps, Python version bump):

```
cd /home/liam/Resource/docker-container/hermes-webui
docker compose down
docker compose build --no-cache
docker compose up -d
```

## Distinguishing WebUI from Dashboard

| Surface | Port | Service | Location |
|---------|------|---------|----------|
| Hermes dashboard | 9119 | `hermes-dashboard.service` (systemd user) | Built into Hermes CLI |
| Hermes WebUI (nesquena) | 8787 | Docker container `hermes-webui-hermes-webui-1` | `/home/liam/Resource/docker-container/hermes-webui/` |

The "Hermes Agent was updated" error only applies to the **Docker container** on port 8787. The systemd dashboard service is fixed by `systemctl --user restart hermes-dashboard.service`.

## Multi-Profile Discovery: Verify the Bind Mount First

The WebUI discovers named profiles only when its mounted Hermes home is the **base** directory containing `profiles/` (normally `~/.hermes`). The single-container Compose volume uses host-side interpolation:

```yaml
- ${HERMES_HOME:-${HOME}/.hermes}:/home/hermeswebui/.hermes
```

If Compose is launched from an active named Hermes profile, the host process can export `HERMES_HOME=~/.hermes/profiles/<name>`. Compose then mounts just that profile as the container's full Hermes home. Because `HERMES_HOME/profiles/` is absent in the container, the switcher cannot enumerate the rest.

### Read-only diagnosis

```bash
cd /home/liam/Resource/docker-container/hermes-webui

# Inspect the source Compose actually resolved; do not assume the YAML fallback won.
docker compose config

# Inspect the live immutable mount.
docker inspect hermes-webui-hermes-webui-1 \
  --format '{{range .Mounts}}{{printf "%s -> %s rw=%t\\n" .Source .Destination .RW}}{{end}}'

# A correct base-home mount exposes named profile directories here.
docker exec hermes-webui-hermes-webui-1 sh -c \
  'for d in "$HERMES_HOME"/profiles/*/; do [ -d "$d" ] && basename "$d"; done'
```

Expected mount: `/home/liam/.hermes` → `/home/hermeswebui/.hermes`; not `/home/liam/.hermes/profiles/<name>`.

Preview the intended Compose resolution without changing anything:

```bash
HERMES_HOME=/home/liam/.hermes docker compose config
```

A mount source cannot change on restart. After scope/approval, recreate explicitly with the base home:

```bash
HERMES_HOME=/home/liam/.hermes docker compose up -d --force-recreate
```

The service's internal `HERMES_HOME=/home/hermeswebui/.hermes` remains correct; this distinction is only about **host-side Compose interpolation**.

### Distinguish missing, inaccessible, and intentionally hidden profiles

The backend's `list_profiles_api()` enumerates the base home and `base/profiles/*`. The frontend only hides a profile explicitly marked `visible: false` in `profile.yaml` (apart from the active profile). Check in order:

1. the named profile directory exists beneath host `~/.hermes/profiles/`;
2. the container has the full base home mounted and can see its `profiles/` children;
3. no profile is metadata-hidden.

## Self-healing watchdog

`scripts/hermes-webui-watchdog.sh` runs every 10m as a `no_agent` cron job (copy at `~/.hermes/profiles/orchestrator/scripts/`). It auto-fixes both failure modes silently when healthy: (1) hermes-agent version mismatch (host pyproject version != container's staged copy at `/app/hermes-agent-src`) -> clears `/app/venv/.deps_installed` + restarts, which is the "agent not responding after a Hermes update" fix; (2) port 8787 down -> restart/recreate container. Outputs nothing when all is well.

## Quick Health Check

```
docker ps --filter name=hermes-webui --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
curl -s -o /dev/null -w "%{http_code}" http://localhost:8787/ 2>&1
```

## Location

```
/home/liam/Resource/docker-container/hermes-webui/
├── docker-compose.yml   # Single-container setup (build: .)
├── docker_init.bash     # Entrypoint — runtime init + agent install
├── Dockerfile           # Image definition
├── .env                 # UID, GID, password, mounts
└── ...                  # WebUI Python source
```

## Permission Model & Access Troubleshooting

The WebUI container runs as the `hermeswebui` user. The init script (`docker_init.bash`) auto-detects the host UID/GID from the mounted `.hermes` or `/workspace` volumes and adjusts the container user to match. This ensures file ownership alignment between container and host.

### Verify UID/GID alignment

```bash
# Check the container runtime user's UID/GID match the host liam user
docker exec hermes-webui-hermes-webui-1 su -c "id" hermeswebui
# Expected: uid=1000(hermeswebui) gid=1000(hermeswebui)
```

### Check what's mounted

```bash
docker inspect hermes-webui-hermes-webui-1 \
  --format '{{json .Mounts}}' | python3 -m json.tool
```

Shows each bind mount's Source (host path) → Destination (container path) and whether it's read-write.

### Verify read/write access

```bash
# Test as the container's runtime user, not root (docker exec defaults to root)
docker exec hermes-webui-hermes-webui-1 sh -c \
  "runuser -u hermeswebui -- sh -c 'touch /workspace/.perm-test && rm /workspace/.perm-test && echo WRITE_OK || echo WRITE_FAIL'"
```

### Unprivileged LXC uid_map detection

If the WebUI container runs **inside an unprivileged LXC** (common on Proxmox), Docker's internal UID namespace is stacked on top of the LXC's subuid mapping. Files inside the container owned by uid=1000 may map to uid=101000 on the Proxmox host — even though `id` inside the LXC shows 1000. This causes "Permission denied" on bind-mounted volumes even when UIDs appear to match.

Detect this with:

```bash
cat /proc/self/uid_map
# Unprivileged LXC shows:  0     100000      65536
# Privileged LXC shows:    0          0  4294967295
```

In an unprivileged LXC, the filesystem is owned by the mapped subuid range. The container's uid=1000 CAN write to the LXC's own filesystem (the mapping is consistent within the LXC), but the bind mount goes through the Docker → LXC → Proxmox host chain. If access still fails:
- Ensure the mounted directory has mode bits that allow the container user (e.g. 0755 for directories, not 0700)
- Or add the `--privileged` flag to the Docker service or convert the LXC to privileged

## Host-Level Access: Docker Socket + SSH Agent

The WebUI agent runs inside a Docker container and can only access the host through bind mounts. To give the agent the same capabilities as the CLI (docker commands, SSH to remote servers), mount the Docker socket and SSH agent socket.

## Host-Level Access: Host CLI Tools (codex, claude, etc.)

To expose host CLI tools (codex, claude, kubectl, etc.) inside the container so the webui agent can run them:

### Diagnosis checklist

1. **Symlinks: are the symlinks absolute (pointing to `/home/liam/...`)?** If yes, they break in-container unless `/home/liam` is mounted at the same path. Test: `docker exec hermes-webui-hermes-webui-1 ls -la /workspace/.local/bin/codex` — symlink target shown. If it starts with `/home/liam/`, it won't resolve inside the container without a `/home/liam:/home/liam` mount.
2. **ELF: does the resolved binary even run?** Test directly via its resolved absolute path (follow symlinks with `readlink -f`). `docker exec ... /workspace/.local/share/claude/versions/2.1.281 --version` — if this works, the ELF is compatible with the container's libc/arch. Codex is a static musl binary; claude is a self-contained ELF. Both work.
3. **Config/auth: does the tool look for config in `$HOME`?** Container `HOME=/home/hermeswebui`. If the tool reads `~/.codex/auth.json` or `~/.claude`, mount the host config dir at the container home path.
4. **PATH: is the binary on default PATH?** The container's default `$PATH` includes `/usr/local/bin` and `/usr/bin`. Mount individual binaries as file binds into `/usr/local/bin/` for zero-entrypoint PATH coverage.

### Apply: compose volume changes

Add these 5 volumes to `services.hermes-webui.volumes` in
`/home/liam/Resource/docker-container/hermes-webui/docker-compose.override.yml`
(keep tracked files clean for git pulls):

```yaml
      - /home/liam:/home/liam
      - /home/liam/.codex:/home/hermeswebui/.codex
      - /home/liam/.claude:/home/hermeswebui/.claude
      - /home/liam/.local/bin/codex:/usr/local/bin/codex
      - /home/liam/.local/bin/claude:/usr/local/bin/claude
```

- `/home/liam:/home/liam` — makes absolute symlinks resolve inside the container (codex's `current -> /home/liam/.codex/packages/standalone/releases/...` chain resolves)
- `~/.codex` + `~/.claude` mounted at container HOME — tools find their auth/config under `$HOME`
- `/usr/local/bin` file binds — Docker resolves host symlinks to their target ELFs; `/usr/local/bin` is in default `$PATH`, no entrypoint changes needed

### Apply and verify (MUST pin HERMES_HOME)

```bash
cd /home/liam/Resource/docker-container/hermes-webui
HERMES_HOME=/home/liam/.hermes docker compose up -d --force-recreate

# Verify as container user, not root
docker exec hermes-webui-hermes-webui-1 sh -c \
  "runuser -u hermeswebui -- sh -c 'which codex claude && codex --version && claude --version'"
```

### Pitfalls

- **Absolute symlinks require matching host path mount.** Bind-mounting only `/home/liam/.local/bin` into container home is not enough — the symlinks inside resolve to `/home/liam/...`, which doesn't exist in the container. Mount `/home/liam:/home/liam` so the symlink chain finds its target.
- **Container user must match host UID for config mounts.** Mounted `~/.codex` and `~/.claude` are owned by host uid=1000(liam). Container `hermeswebui` UID=1000 — read/write works. If UIDs mismatch, config writes fail silently (auth saving, session history).
- **File binds pin a specific resolved binary.** If host codex auto-updates (codex self-updates), the container still runs the earlier version until the next container recreate. The mounted file is the inode at mount time. Not a problem for normal use — version drift only until the next recreate.
- **Always pin HERMES_HOME when running compose from an agent session** (see dedicated section below). Without it, only a single profile is mounted and the agent install breaks.

## Host-Level Access: Docker Socket + SSH Agent (continued)

### Docker socket mount

Add to `docker-compose.yml`:

```yaml
volumes:
  - /var/run/docker.sock:/var/run/docker.sock

# Docker group GID on host: run `getent group docker | cut -d: -f3`
group_add:
  - "991"
```

The init script auto-adds the host GID to hermeswebui's supplementary groups. Verify:

```bash
docker exec hermes-webui-hermes-webui-1 sh -c \
  "runuser -u hermeswebui -- id | grep docker"
```

The slim image doesn't ship the `docker` CLI. Install it:

```bash
docker exec hermes-webui-hermes-webui-1 sh -c \
  "apt-get update -qq && apt-get install -y -qq docker.io"
```

### SSH agent socket mount

**On the host**, ensure the SSH agent is running and keys loaded:

```bash
systemctl --user start ssh-agent.service
ssh-add ~/.ssh/id_ed25519
ssh-add ~/.ssh/id_rsa_work
ssh-add ~/.ssh/github
```

Auto-load keys on boot via `~/.ssh/config`:

```
Host *
    AddKeysToAgent yes
```

**In `docker-compose.yml`**:

```yaml
volumes:
  # Linux with systemd: /run/user/<UID>/openssh_agent
  # macOS: $SSH_AUTH_SOCK
  - /run/user/1000/openssh_agent:/home/hermeswebui/.ssh/agent.sock

environment:
  - SSH_AUTH_SOCK=/home/hermeswebui/.ssh/agent.sock
```

### Full compose snippet

Add to `docker-compose.override.yml` (not the tracked file):

```yaml
services:
  hermes-webui:
    volumes:
      - ${HERMES_HOME:-${HOME}/.hermes}:/home/hermeswebui/.hermes
      - ${HERMES_WORKSPACE:-${HOME}/workspace}:/workspace
      - /var/run/docker.sock:/var/run/docker.sock
      - /run/user/1000/openssh_agent:/home/hermeswebui/.ssh/agent.sock
    environment:
      - SSH_AUTH_SOCK=/home/hermeswebui/.ssh/agent.sock
    group_add:
      - "991"
```

After adding, restart:

```bash
cd /home/liam/Resource/docker-container/hermes-webui && docker compose down && docker compose up -d
```

### Verify from inside the container

```bash
# Docker
docker exec hermes-webui-hermes-webui-1 sh -c \
  "runuser -u hermeswebui -- docker ps"

# SSH agent keys
docker exec hermes-webui-hermes-webui-1 sh -c \
  "runuser -u hermeswebui -- sh -c 'SSH_AUTH_SOCK=/home/hermeswebui/.ssh/agent.sock ssh-add -l'"

# SSH connectivity (GitHub)
docker exec hermes-webui-hermes-webui-1 sh -c \
  "runuser -u hermeswebui -- sh -c 'SSH_AUTH_SOCK=/home/hermeswebui/.ssh/agent.sock ssh -T -o StrictHostKeyChecking=accept-new git@github.com'"
```

## Always pin HERMES_HOME when running Compose from an agent session
An agent session running inside a named profile (e.g. orchestrator) exports
`HERMES_HOME=~/.hermes/profiles/<name>`. Any `docker compose` command (up, restart,
recreate, config) run from that session interpolates the PROFILE as the mount, so the
container cannot see `hermes-agent` and boots with "AIAgent not available". Always
prefix compose commands explicitly:

```bash
HERMES_HOME=/home/liam/.hermes docker compose up -d --force-recreate
```

Verified failure (2026-09): recreated without the prefix -> mount was
`/home/liam/.hermes/profiles/orchestrator` -> agent install skipped.

## Scope Confirmation Before Docker Work

“Hermes WebUI” can refer to either the Docker-based `nesquena/hermes-webui` service on port 8787 or the native `hermes dashboard` service (historically port 9119). **Do not infer Docker from the phrase alone or from the repository in the current working directory.**

Before inspecting, restarting, or changing either surface:

1. Ask which UI the user means if they have not specified it.
2. If they say non-Docker, native, or dashboard, keep `/home/liam/Resource/docker-container/hermes-webui/` and all Docker containers strictly out of scope.
3. If they say Docker, container, or port 8787, follow this skill’s Docker workflow.
4. **Still prove the requested port's live owner before acting.** A valid Docker checkout and an explicit Docker preference do not prove Docker is serving the port:
   ```bash
   ss -ltnp | grep -E ':8787\b' || true
   docker ps --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'
   curl -sS -I --max-time 10 http://127.0.0.1:8787/ || true
   ```
   If a native process owns `8787`, do not start or recreate Compose: it will conflict. Assess the active process and persistent launcher, then obtain approval for an explicit native-versus-Docker migration decision.

## Image/Vision Support in WebUI Sessions

The WebUI ships native image upload support (confirmed from the webui source — the composer accepts `image/*` files and the backend routes image content natively). When it works correctly, uploaded images arrive as native image parts in the agent context rather than being sent through the auxiliary vision pipeline (subagent).

### Routing pipeline

The agent's `image_routing.py` decides per-turn how images are handled:

1. Checks the session model's vision capability — resolved from models.dev capability data, `model_overrides`, or `model.supports_vision` in config.yaml
2. If the model is classified as vision-capable: images embed as native image parts directly in the conversation — no subagent, no `vision_analyze` tool needed
3. If the model is classified as text-only (or capability is unknown): images route through the auxiliary vision model (configured under `auxiliary.vision` in the profile's config.yaml) via a subagent call

The `vision_analyze` tool (from the `vision` toolset) is a separate fallback — it stays loaded regardless of model capability, but the WebUI platform may suppress it based on platform toolset configuration.

### Why images may fall through to auxiliary vision

If the session model IS vision-capable (confirmed by OpenRouter's API) but images still route through a subagent, the cause is likely in the profile's config.yaml:

1. **Missing `supports_vision` flag** — the profile config has `toolsets: [..., vision]` but no `model.supports_vision: true` on the model. The runtime may classify an unrecognized model as text-only, suppressing native image embedding.

2. **Explicit `auxiliary.vision` backend outranks supports_vision (verified 2026-10-15, orchestrator / z-ai/glm-5.3-flash)** — in `auto` image-input mode, `decide_image_input_mode()` in `agent/image_routing.py` returns `text` whenever `auxiliary.vision` names a concrete provider/model, EVEN when `model.supports_vision: true` is set. Symptom: model tries OCR/shell hacks then "dispatching a vision-capable subagent". Fix: set `agent.image_input_mode: native` (absolute override — checked before the aux-vision shortcut) or blank out `auxiliary.vision`. Keep `supports_vision: true` too; it is the fallback if `native` is ever removed.

### Fix (verified 2026-10-15 on orchestrator profile / z-ai/glm-5.3-flash)

Add to the profile's `config.yaml` under the `model:` section:

```yaml
model:
  default: <model-name>
  provider: <provider>
  supports_vision: true
```

And add a `webui` entry under `platform_toolsets`:

```yaml
platform_toolsets:
  webui:
    - vision
    - clarify
    - delegation
    - file
    - memory
    - skills
    - terminal
    - todo
    - web
    - kanban
```

Apply: start a fresh WebUI session. Verify by uploading an image — if it arrives as a native image part (no "using subagent" message in the response), the fix works.

### Diagnostic: verify model vision capability

```bash
curl -s https://openrouter.ai/api/v1/models | \
  python3 -c "import sys,json; d=json.load(sys.stdin); [print(m['id'], m.get('architecture',{}).get('input_modalities')) for m in d['data'] if 'glm-5.3' in m['id']]"
```

Expected: `['text', 'image', 'video']` for a vision-capable model.

## Gateway/API Server Chat Routing

Current `nesquena/hermes-webui` versions can use Hermes Agent's API Server as a chat backend without delivering the API credential to the browser. Confirm the checked-out version supports gateway routing, then obtain approval before changing a secret or restarting a service:

```text
HERMES_WEBUI_CHAT_BACKEND=gateway
HERMES_WEBUI_GATEWAY_BASE_URL=http://127.0.0.1:8642
HERMES_WEBUI_GATEWAY_API_KEY=<matching API_SERVER_KEY>
```

- Store `HERMES_WEBUI_GATEWAY_API_KEY` in protected owner-only secret storage or the service environment; never browser JavaScript, source control, or ordinary logs.
- Set `HERMES_WEBUI_GATEWAY_USE_RUNS_API=true` only if approval cards for guarded tool runs are needed.
- Preserve the API Server's loopback binding. A native WebUI on the same host can use `127.0.0.1:8642`; a bridge-networked Docker container cannot access that host-loopback listener without an intentional networking/API-listener change.
- Identify the actual supervisor/launcher for the active WebUI before editing settings; restart only that WebUI process, never the API Server, dashboard, Studio, or unrelated containers.
- Validate both local health endpoints, then sign in normally and use the WebUI's redacted agent diagnostic plus a harmless chat request. Never bypass the WebUI login gate to test routing.

## Pitfalls

- **`.deps_installed` can mask install failures:** If the init script's `uv pip install` fails mid-run (disk full, network timeout, marker incompatibility), the script may still create `/app/venv/.deps_installed` and proceed to the web server. A subsequent `docker compose restart` skips reinstall entirely. Always verify logs for `ERROR` or `Failed` after a restart, not just the container health. If those appear, `rm -f /app/venv/.deps_installed` and restart again.
- **Do not revert the editable agent install to non-editable.** Upstream hermes-agent rejects non-editable `uv pip install` of its source (`RuntimeError: Building wheels or sdists ... not supported`). Keep `-e`, and ensure the staged source lives at a persistent path (`/app/hermes-agent-src`) that is NOT deleted after install. On older checkouts where the install was non-editable + `/tmp/...` + `rm -rf`, `git pull` to upstream instead of patching by hand.
- **Restarting the container alone does NOT fix a stale Hermes** — you must clear `.deps_installed` first.
- **Slim image lacks `libatomic1`** — on agent rebuild the in-container node staging fails with `libatomic.so.1: cannot open shared object file`. Fix: `docker exec hermes-webui-hermes-webui-1 apt-get install -y libatomic1`, then `hermes pm doctor`. Ephemeral: lost on container recreate.
- The `docker_init.bash` emits a warning: *"hermes-agent source mount is writable"* — this is normal for the single-container compose layout; the multi-container setup uses `:ro` mounts.
- Container hostname is `hermes` at `10.2.1.136` — do not confuse with the Proxmox host at `10.2.1.134`.
- The `.env` file stores the WebUI login password and UID/GID. Don't leak it.
- **Docker socket security**: mounting `/var/run/docker.sock` gives the container root-equivalent access to the Docker daemon. Only do this when you trust the container's code.
- **SSH agent socket path varies**: on Linux with systemd it's `/run/user/<UID>/openssh_agent`. On macOS check `$SSH_AUTH_SOCK`. On older systems it may be in `/tmp/ssh-*`.
- **Keys must be pre-loaded**: the SSH agent socket is just a pipe — keys must be loaded on the host side before the container can use them. `AddKeysToAgent yes` in `~/.ssh/config` handles this on first use.
- **Proxmox host firewall blocks external access**: when the WebUI responds on localhost and the container IP inside the LXC but external machines get `ERR_CONNECTION_REFUSED`, the Proxmox host firewall is likely blocking the port. See `references/proxmox-host-firewall.md` for diagnosis and fix. The tell: `iptables` is not installed inside the LXC.