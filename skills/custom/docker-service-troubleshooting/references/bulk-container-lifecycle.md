# Bulk Container Lifecycle Operations

Safe procedures for listing, bulk-removing, and auditing containers on this host.

## Approval gate (required before ANY multi-container removal)

This user requires explicit approval before state-changing operations. The approval must name the exact containers and show the user understands the scope.

### Why enumerate is not optional

When the user says "remove everything except X," they may not realize what "everything" includes — running databases with live data, long-running services (open-webui, code-server, whoogle, finance-dashboard), and old exited containers. **Always enumerate every match before asking.**

## Procedure

### 1. Read-only inventory

```bash
docker ps -a --format '{{.Names}}	{{.Image}}	{{.Status}}'
```

Use `-a` (all) — exited containers are still matches and may hold named volumes or networks.

### 2. Build the keep-list

Keep names are joined with `|` for a single regex, anchored with `^` and `$` so partial name matches don't accidentally keep or delete:

```bash
KEEP="obsidian-webtop|nomma-it-app-nomma-it-app-1|nomma-it-app-caddy-1|nomma-it-app-postgres-1|hermes-webui-hermes-webui-1"
```

### 3. Derive and display the kill-list

```bash
docker ps -a --format '{{.Names}}' | grep -Ev "^($KEEP)$"
```

**Pitfall: unanchored regex** — without `^($KEEP)$`, a keep name of `web` matches `hermes-webui-1`. Always anchor both ends.

### 4. Classify and present for approval

Categorize what you see in the kill-list before asking:
- **Running DB containers** (postgres with live data) — highest risk, flag explicitly
- **Running long-lived services** (UIs, proxies, auth)
- **Exited containers** (safe, state already gone)
- **Dangling/anonymous** containers (safe)

Present as a question with concrete choices, not a yes/no. Three-option format works:

```
Remove all N (full cleanup)
Only the explicitly listed ones (narrow)
Listed ones + exited/stale, keep running services (middle)
```

### 5. Execute

```bash
docker rm -f $KILL_LIST
```

**`docker rm -f` removes containers only, never volumes.** Docker volumes persist unless explicitly removed with `docker volume rm`. This is a safety property — data-survives-removal means a mistake does not lose data.

### 6. Verify

```bash
docker ps -a --format '{{.Names}}	{{.Status}}'
docker volume ls -q
```

Confirm only the keep-list containers remain, and report the surviving volume list separately.

## Pitfalls

### Regex anchoring

Always `^($KEEP)$`. `grep -v` without anchors will exclude any name that *contains* a keep-pattern as a substring, not just exact matches.

### Postgres containers — data is NOT in the container

`docker rm -f postgres-container` removes the container, but the database data lives in a named volume (`project_db_data`). Both `docker ps -a` (container gone) and `docker volume ls -q` (volume still there) must be checked to assess actual data loss risk.

### Named volumes are invisible to `docker ps`

`docker ps -a` shows containers. `docker volume ls` shows volumes. A removed container still has orphaned volumes unless explicitly cleaned. Always check both.

### Dry run trap

There is no `docker rm --dry-run`. The filter-build-verify loop (steps 1-3) is the only dry run. Verify the grep output contains exactly what you intend to remove before passing it to `docker rm -f`.

### Shared images stay

`docker rm -f container` does not remove the image. If multiple containers use `postgres:16-alpine`, removing one does not affect the others. Clean images separately with `docker image prune -a` only when you have confirmed no remaining container uses them.

## One-liner reference

```bash
# Full inventory
docker ps -a --format '{{.Names}}\t{{.Image}}\t{{.Status}}'

# Build keep-list
KEEP="webtop|nomma-it-app-nomma-it-app-1|hermes-webui-1"

# Preview kill-list
docker ps -a --format '{{.Names}}' | grep -Ev "^($KEEP)$"

# Execute (after approval)
docker rm -f $(docker ps -a --format '{{.Names}}' | grep -Ev "^($KEEP)$")

# Verify
docker ps -a --format '{{.Names}}\t{{.Status}}'
```