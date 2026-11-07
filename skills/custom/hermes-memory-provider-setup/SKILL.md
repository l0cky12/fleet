---
name: hermes-memory-provider-setup
description: "Use when configuring Honcho as the Hermes memory provider."
version: 1.0.0
---

# Hermes Memory Provider Setup

## Procedure

### 1. Verify the provider backend

```shell
curl -s -m 5 -o /dev/null -w "%{http_code}" http://<host>:<port> 2>&1
# Expected: 404 on root = alive. Failure = down.
```

### 1a. Inventory profiles before writing

Iterate profile directories to find which ones lack `honcho.json`. The **default profile** lives at the root `~/.hermes/`, not under `profiles/default/`:

```shell
cd <hermes-home>
for d in profiles/*/; do n=$(basename "$d"); test -f "$d/honcho.json" || echo "MISSING: $n"; done
# Default profile:
test -f honcho.json || echo "MISSING: default (root)"
```

Also read two or three existing honcho.json files to confirm the convention pattern before writing:

```shell
for p in forge oracle aegis; do /usr/bin/cat "profiles/$p/honcho.json"; echo '---'; done
```

### 1b. Discover workspace names on the server

Before assigning a workspace, query the Honcho server to find existing workspaces (preserve history — don't create a fresh workspace for a profile that has accumulated memory):

```shell
# Get the spec to confirm routes
curl -s -m 8 http://<honcho-server>:8000/openapi.json | python3 -c "import json,sys; d=json.load(sys.stdin); print('\n'.join(p for p in sorted(d['paths']) if 'workspace' in p))"
```

The v3 API uses `/v3/workspaces/list` (POST with `{}`). If curl POST is blocked by a shell wrapper, use Python urllib:

```shell
python3 -c "
import json, urllib.request
req = urllib.request.Request('http://<honcho-server>:8000/v3/workspaces/list',
    data=json.dumps({}).encode(), headers={'Content-Type':'application/json'}, method='POST')
with urllib.request.urlopen(req, timeout=8) as r:
    d = json.load(r)
items = d if isinstance(d,list) else d.get('items') or d.get('data') or []
workspaces = sorted(w.get('id') or w.get('name') for w in items)
print('\n'.join(workspaces))
"
```

If the target workspace name already exists (e.g. `hermes` for the orchestrator's migrated memory), **preserve it** — do not start fresh.

### 2. Per-profile config: honcho.json

Create `honcho.json` in each profile directory. The default profile's file goes at the root: `~/.hermes/honcho.json` (not under `profiles/default/`).

Template:
{
  "hosts": {
    "hermes_<profile>": {
      "peerName": "liam",
      "aiPeer": "hermes-<profile>",
      "workspace": "hermes-<profile>",
      "pinUserPeer": false,
      "observationMode": "directional",
      "writeFrequency": "async",
      "recallMode": "hybrid",
      "dialecticCadence": 2,
      "dialecticReasoningLevel": "low",
      "sessionStrategy": "per-session",
      "enabled": true,
      "saveMessages": true
    }
  },
  "baseUrl": "http://<honcho-server>:8000"
}
```

**Peer naming:** Each profile gets a unique workspace (`hermes-<profile>`) and aiPeer (`hermes-<profile>`). User peer is always `liam`. Two profiles must never share a workspace — they'll read each other's memory.

**Preserve existing workspaces** when a profile has accumulated session history (e.g. orchestrator with 563 sessions in workspace `hermes`). Check the profile's existing honcho.json or query the server — don't start fresh.

### 3. Set memory.provider in config.yaml

Set `memory.provider: honcho` in each profile's `config.yaml`. **Caution:** `grep -m1 'provider:'` hits the model provider section first. Target the memory block with:
```shell
grep -A3 '^memory:' <profile>/config.yaml
```

Cases:

- **Has `memory.provider: ''`** — patch `''` → `honcho`
- **Has no `memory:` block** — append minimal memory section with provider only
- **Has no config.yaml at all** — create minimal config with just the memory provider, or skip and report. Do not fabricate a full config from another profile.

**Backup before every edit:** `config.yaml.bak-honcho-<YYYYMMDD>`. Validate YAML after:
```shell
python3 -c "import yaml; yaml.safe_load(open('config.yaml'))"
```

### 4. Migrate existing memory

For each profile with non-empty `memories/MEMORY.md` or `memories/USER.md`:

1. Read the file content
2. Upload it to the Honcho workspace under the `liam` user peer (wrap in `<prior_memory_file>` with `source=local_memory` metadata)
3. Verify by reading messages back — content must byte-match

**Do not delete local files.** They are inert backups now — Honcho is the retrieval source. Per-session strategy means auto-migration on first start is a no-op; manual upload is required and won't duplicate.

### 5. Verification

Primary check (when `hermes` CLI works):

```shell
hermes -p <profile> honcho status
```

Check each profile's output:
- Enabled: True
- Workspace matches per-profile name (or preserved legacy)
- AI peer: hermes-<profile>
- User peer: liam
- Session strategy: per-session
- No connection failures

Also verify the SDK can list peers in each workspace (SDK or Honcho API).

**Fallback verification (broken CLI):** When `hermes -p <profile> honcho status` fails (e.g. rtk wrapper, broken venv), verify coverage independently by checking every profile has both files:

```shell
cd <hermes-home>
for cfg in profiles/*/config.yaml; do
  prof=$(basename "$(dirname "$cfg")")
  has_json=$(test -f "profiles/$prof/honcho.json" && echo YES || echo NO)
  has_mem_provider=$(grep -A3 '^memory:' "profiles/$prof/config.yaml" | grep -q 'provider: honcho' && echo YES || echo NO)
  echo "$prof: json=$has_json  memory.provider=$has_mem_provider"
done
# Also check default (root)
default_json=$(test -f config.yaml && echo YES || echo NO)
default_mem=$(grep -A3 '^memory:' config.yaml | grep -q 'provider: honcho' && echo YES || echo NO)
echo "default: json=$(test -f honcho.json && echo YES || echo NO)  memory.provider=$default_mem"
```

## Pitfalls

- **Webui/default profile host key MUST be `hosts["hermes"]`** — `profile_host_key('default')` returns the bare HOST constant (`"hermes"` in plugins/honcho/client.py), never `hermes_default`. A root honcho.json with only `hosts["hermes_default"]` is silently unread by the webui, which reports "no user peer / memory off" even though peerName is set. Symptom seen 2026-10-16 on the webui install; fix = add a `hermes` block (keep the old one). Verify by replaying `profile_host_key` + `_host_block` against every profile's honcho.json.

- **No gateway restart needed** — provider config applies on next session start, not gateway level. Do not restart the gateway.
- **No config.yaml → can't set provider** — profiles without a live config cannot receive the change without creating one. That requires user approval.
- **Honcho plugin required** — the Hermes Honcho plugin must be installed (and `honcho-ai` Python package in the Hermes venv) before `provider: honcho` works. Missing plugin = "unknown provider".
- **Char limit irrelevant under Honcho** — `memory_char_limit` applies only to the built-in file provider. Under Honcho, that cap is not enforced.
- **Per-session + manual migration** — auto-migration is a no-op under per-session strategy. Manual seeding is correct and won't re-trigger.
- **Dead /home/liam paths** — buzz CLI, MCP commands referencing `/home/liam/...` fail in containerized deployments. Not related to Honcho config, but can cause distracting errors. Disable buzz or fix paths.
- **Install target: gateway runtime python, not the 3.11 venv** — The gateway runs on the hermes toolchain runtime (e.g. `/home/liam/.hermes/tools/python-3.14.7+<date>-linux-x64/bin/python3`), NOT `~/.hermes/hermes-agent/venv`. honcho-ai installed only in the venv leaves every gateway in-process session failing with `honcho-ai is required`. Install with: `<runtime-python> -m pip install honcho-ai==<version>` (match the version in the venv to avoid SDK/server mismatch). One install fixes all profiles served by that runtime. Note the toolchain dir name contains `+` — quote paths.
- **Import name is `honcho`, dist-info is `honcho_ai`** — verify with `<runtime-python> -I -c "import honcho, importlib.metadata as m; m.version('honcho-ai')"`. Importing `honcho_ai` always fails and looks like a missing package.
- **"Honcho session could not be initialized" — generic catch-all** — This error means session init raised an exception that wasn't caught as a specific auth/resolve failure. The real exception is only logged via `logger.warning()` on the **gateway process**, never returned to the tool caller. Root causes (check in this order): (1) `honcho-ai` package not installed in the runtime venv — check import, (2) `honcho-ai` installed but metadata (dist-info) missing — check `importlib.metadata.version('honcho-ai')`, (3) client/server API version mismatch — check the server's OpenAPI spec vs the SDK's route strings. To diagnose: find the gateway log (`grep -i honcho /path/to/agent.log`), check the three causes above, then fix. See `references/honcho-troubleshooting.md` for the full diagnosis flow.
- **Webui vs container: correct venv path** — In the webui deployment (non-containerized, port 8787), the Hermes runtime venv is at `/home/liam/.hermes/hermes-agent/venv/`. In the containerized deployment (gateway/dashboard), it's `/app/venv/`. Always check both — if the first exists, use it; otherwise fall back to `/app/venv`. The profile-level shim script at `~/.hermes/profiles/<name>/home/.local/bin/hermes` shows the actual exec path.
- **Profiles without memories/ dir** — nothing to migrate, skip cleanly.

## Querying memory after setup

Once Honcho is connected, see `references/honcho-api-query.md` for API patterns to read memory back: listing and paginating conclusions, semantic search with directional filters, peer cards, and session enumeration. That reference also covers the server's quirks (50-item page cap, `peerId` filter no-op in list, CORS restrictions).

## Related

- `hermes-gateway-operations` — config editing and gateway lifecycle
- `evidence-backed-hermes-audits` — read-only inventory before config changes
- `references/honcho-api-query.md` — querying and paginating memory (in this skill)
