---
name: docker-service-troubleshooting
description: Debug broken Docker services — logs, config, permissions.
category: devops
triggers:
  - "Docker container keeps restarting / has errors"
  - "Fix [service] in Docker"
  - "Container logs show permission denied"
  - "owned by UNKNOWN:UNKNOWN"
  - "config is stale / wrong version"
  - "extract the default config from the image"
  - "get the stock settings.yml out of the container"
  - "worker keeps restarting / restart-loop"
  - "ZodError in container logs"
  - "env validation / env schema failure"
---

# Docker Service Troubleshooting

Diagnose and fix a broken Docker service running on a remote (or local) host. Covers the general pattern of "service is up but broken, logs show errors, config or permissions are wrong" — independent of the specific application.

## Workflow

### Phase 0: Reach the host (SSH bootstrap)

When you have no SSH key on the target host:

```bash
# 1. Generate key (skip if ~/.ssh/id_ed25519* already exists)
ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519 -N ""

# 2. Copy to remote host (run from a terminal with password access)
ssh-copy-id -i ~/.ssh/id_ed25519.pub liam@HOST

# 3. Future access with explicit key path
ssh -i ~/.ssh/id_ed25519_home liam@HOST
```

When `ssh-copy-id` cannot run (remote host only allows key auth), the user must add the public key manually from a privileged session on the remote host — the agent should block with a clear reason rather than guessing a password.

### Phase 1: Read the logs

Read the most recent errors (don't skim all 10,000 lines):

```bash
ssh -i ~/.ssh/id_ed25519_home liam@HOST 'docker logs CONTAINER --since 5m 2>&1 | tail -60'
```

Look for:
- **Exit code 1 / FATAL** — service crashing, not a config tweak
- **"not owned by" / permission denied** — volume UID mismatch
- **Engine load errors** — stale engine references in config
- **WARNING about /etc/searxng or config dir ownership** — volume mounted but wrong UID

### Phase 2: Extract stock config from the running image

When the config file has stale/outdated settings (engines that no longer exist, wrong version), **extract the reference config from the exact image tag in use** rather than hand-writing one:

```bash
IMG=$(ssh liam@HOST 'grep -A2 "image:" ~/docker/compose.yml | grep searxng | head -1 | awk "{print \$2}"')
ssh liam@HOST 'docker run --rm '$IMG' cat /etc/searxng/settings.yml > ~/docker/config/settings.yml.new'
```

Generic pattern for any service where the image ships a reference config:
```bash
docker run --rm IMAGE_NAME cat /path/to/default/config > local/config.yml
```

Then inject the real `secret_key` from the running container or a generated key into the extracted config before applying.

### Phase 3: Fix volume permissions with an alpine sidecar

When the container complains about UNKNOWN:UNKNOWN or wrong ownership on mounted config/data directories:

```bash
docker run --rm -v /host/path/config:/cfg alpine sh -c "
  chown -R UID:GID /cfg
  chmod 644 /cfg/* 2>/dev/null"
```

**Finding the UID:GID**: Check the image's `/etc/passwd`:
```bash
docker run --rm IMAGE_NAME id searxng
```
When the image user isn't known, 977:977 is a common self-hosted service UID (SearXNG, some others).

### Phase 4: Inject a new config file via alpine sidecar

When the config directory is owned by the container UID and your SSH user can't write:

```bash
docker run --rm \
  -v /host/path/config:/cfg \
  -v /tmp/new_config.yml:/new:ro \
  alpine sh -c "
    cp /new /cfg/settings.yml
    chown UID:GID /cfg/settings.yml"
```

### Phase 5: Apply config edits with Python via sidecar

When YAML edits are complex or sed quoting fights SSH escaping:

```bash
cat > /tmp/script.py << 'EOF'
# Your Python edit logic
import re
lines = open('/tmp/input.yml').readlines()
# ...
open('/tmp/output.yml', 'w').write('\n'.join(lines))
EOF

docker run --rm -v /host/path/config:/cfg -v /tmp/script.py:/script.py:ro python:3-alpine sh -c "
  python3 /script.py
  chown UID:GID /cfg/settings.yml"
```

### Phase 6: Restart and verify

```bash
docker restart CONTAINER
sleep 10
docker logs CONTAINER --since 30s 2>&1 | grep -ciE "error|fatal|exception"
curl -s -o /dev/null -w "%{http_code}" http://localhost:PORT/
```

### Phase 7: Test specific service features

For services with pluggable backends (search engines, data sources, API backends):

```bash
# Wait 60-120 seconds between test bursts to avoid rate limits
for E in backend1 backend2; do
  N=$(curl -s -A "Mozilla/5.0" "http://localhost:PORT/search?q=test&engines=$E" | grep -cE "<article")
  echo "$E: $N results"
  sleep 3
done
```

## Common Patterns & Pitfalls

### YAML duplicate key (last wins)

YAML silently overwrites earlier keys with later ones — the **last** `key: value` wins. A generated config may append a second `secret_key:` line, making the original correct value a no-op.

**Fix**: Remove or edit the duplicate. Never assume the first occurrence is authoritative — always check with `grep -n '^pattern' config.yml`.

### Host-network containers invisible in docker ps port column

A container using `network_mode: host` (or `--net=host`) binds directly to the host's network stack. `docker ps --format '{{.Names}} {{.Ports}}'` shows port MAPPINGS only for bridge/NAT containers — host-network containers appear WITHOUT a ports entry, making them invisible to `docker ps | grep :PORT`.

**Detection:** When a port is reachable (curl succeeds, `ss -tlnp` shows a listener) but `docker ps` shows no container mapping that port:
1. Check the compose file's `network_mode:` field — `host` explains the absence
2. List all containers and match them to the compose project: `docker ps --format '{{.Names}} {{.Image}} {{.Status}}'`
3. Use `ss -tlnp` on the Docker host (not inside a container) — it shows ALL listeners including host-network container processes
4. `curl -sS http://127.0.0.1:PORT/` to confirm the service responds even when docker ps port column is empty

**Root cause:** Docker's port-column display follows the same rules as `docker port CONTAINER` — it reports `ports:` mappings in the compose/service definition, not actual listeners. Host-network containers have no `ports:` mapping because they share the host's netns directly.

### Config from image vs hand-written

Always prefer `docker run --rm IMAGE cat /path/to/config` over hand-writing config from memory or web search. The image's bundled config references engines, plugins, and features that actually exist in that image version. Configs from 6+ months ago reference removed features.

### Rapid testing triggers rate limits

A loop of 6+ rapid API requests from the same IP will trigger per-IP rate limits. Space tests with `sleep 3` between calls. If CAPTCHA/429 appears, wait 60-120 seconds before re-testing.

### Container logs and the "but it's healthy" trap

`docker ps` showing `healthy` (or `Up`) does NOT mean the service is error-free. Always read `docker logs` after restart to catch engine-load errors, config parsing failures, etc.

#### Split-stack trap: app healthy, worker crashes silently

In compose stacks with a separate background worker (Next.js + Prisma, Celery, queue consumers), the worker validates its *own* environment on boot and can exit with `ZodError` while the web app passes its healthcheck. Never assume the worker is OK because the web container is healthy — check both:

```bash
docker compose logs app --tail 10
docker compose logs worker --tail 10
```

If the worker shows `ZodError` / `worker stopped unexpectedly`, the env schema is rejecting a value — see the Node.js env validation pattern below.

### Node.js env validation crash (ZodError)

When a Dockerized Node.js/Next.js process exits at startup with `errorClass:"ZodError"`, the Zod env schema is rejecting a runtime value.

**Diagnostic path:**
1. Locate the schema — `src/lib/env.ts`, `src/env.ts`, or the project's env module
2. Read the full schema — the `z.object({...})` checks (min length, URL protocol, regex) are obvious; the hidden rules live in `.superRefine()` which adds **cross-field validation**
3. Common `superRefine` gates in self-hosted apps:
   - HTTPS requirement when `NODE_ENV=production` — HTTP-only LAN URLs fail this
   - Callback URI origin must match `APP_URL` origin — mismatch fails validation
   - Placeholder-value detector (`change_|your_|example\\.com|base64_`) catches template strings left in `.env`
   - Paired-key check — previous encryption key requires its version field set
4. Check which `path` the ZodError reports — it's the field name embedded in the error object

**Fix:** The `superRefine` captures are intentional design constraints. Don't remove them — fix the `.env` value. For the HTTPS-in-production gate, you need a reverse proxy terminating TLS with `APP_URL` set to the public `https://` hostname.

Full reference: `references/node-env-zod-error.md`

### Container env inspection via docker inspect (no-exec)

Read a container's environment variables without exec-ing into it — works on distroless images, stopped containers, and before the entrypoint has run:

```bash
# Full env as JSON array
docker inspect CONTAINER --format '{{json .Config.Env}}'

# Peek at variable names only (zero secret exposure)
docker inspect CONTAINER --format '{{json .Config.Env}}' | tr ',' '\n' | grep -o '^"[A-Z_]*='

# Show values but redact secrets
docker inspect CONTAINER --format '{{json .Config.Env}}' | tr ',' '\n' | grep -vE '(SECRET|PASSWORD|KEY|TOKEN|CREDENTIAL|TOKEN)='

# Filter to specific vars
docker inspect CONTAINER --format '{{json .Config.Env}}' | tr ',' '\n' | grep -E '"(HOST|PORT|URL|MODE|DATABASE|LOCAL_AUTH)='
```

Use this to:
- See what env overrides compose/--env-file actually resolved to
- Check env values BEFORE the app starts — `docker exec CONTAINER env` runs a new exec process that may inherit additional paths or shell profiles not present at startup
- Debug env validation failures — the ZodError / schema-rejection field name matches what the env var actually contains
- Discover what env vars a container expects when the compose docs are sparse

Contrast with `docker exec CONTAINER env`: `docker inspect .Config.Env` shows the pristine startup environment passed to the entrypoint; `docker exec env` shows whatever the exec shell passes through, which can differ in edge cases (explicit shell init files, different PATH handling).

## References

- `references/searxng-settings-recovery.md` — full walkthrough of a SearXNG Docker deployment fix: nested config directories, duplicate secret_key, stale engines, engine-level CAPTCHA testing, egress IP diagnosis
- `references/node-env-zod-error.md` — Node.js/Next.js env validation crash: ZodError, superRefine gates, worker-vs-app split-stack trap
- `references/ssh-bootstrap-remote-host.md` — SSH key bootstrap for remote host access
- `references/port-conflict-resolution.md` — scan ports, discover conflicts, pick the next free slot
- `references/bulk-container-lifecycle.md` — bulk container removal with approval gate: inventory, keep-list regex, kill-list classification, execution, verification
- `references/code-server-docker-deploy.md` — deploy codercom/code-server: compose, volume ownership (UID 1000), password auth, verification