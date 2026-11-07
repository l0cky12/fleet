# NOMMA IT App — Local (homelab) TEST deploy on the host's own Docker

Use this when Liam wants a quick test instance on the homelab host (e.g. LXC
10.2.1.136), NOT the prod host 10.1.0.112. No Ansible, no ssh, no git/ssh
state changes, no vault, no prod overlay.

## Base compose only
- Use `docker-compose.yml` ONLY. Do NOT use `docker-compose.prod.yml` (that adds
  Caddy + internal CA + vault-encrypted prod secrets and points at the prod domain).
- `docker-compose.yml` defines `postgres` (postgres:16-alpine, db/user `nomma`,
  password `${POSTGRES_PASSWORD:-changeme}`) and `nomma-it-app` (build from repo
  Dockerfile, maps **host 443 -> container 3000**).
- Health endpoint: **`GET /api/health`** -> `{"status":"ok"}` (see `server/index.ts`).
- Startup: `server/index.ts` applies `server/db/migrations/*.sql` idempotently on
  boot (fresh volume -> also runs `init.sql`). Log line to look for:
  `Applied N database migration(s)` then `Server running on port 3000`.

## Commands
```bash
cd /home/liam/Projects/nomma-it-app
docker compose build          # builds nomma-it-app:latest (tsc -b && vite build)
docker compose up -d          # starts postgres + app; depends_on postgres healthy
docker compose ps             # expect postgres healthy, app Up, 0.0.0.0:443->3000
curl -sS -o /dev/null -w "%{http_code}\n" http://localhost:443/api/health   # 200
curl -sS -o /dev/null -w "%{http_code}\n" http://10.2.1.136:443/api/health  # 200 (LAN)
ss -ltnp | grep -E ':(443|5432)'
```
- Leave the stack running (do NOT `docker compose down` at the end).
- Report the URL in the **explicit `http://<host>:443` form** — browsers default
  to https on port 443, so spell out `http://`.

## PITFALL — app crash-loops: `password authentication failed for user "nomma"`
**Symptom:** `docker compose ps` shows `nomma-it-app` in `Restarting (1)`; logs show
`Failed to start server: Error: Migration ... failed: password authentication failed`.
**Root cause:** the app's `DATABASE_URL` password is **hardcoded** in
`docker-compose.yml` (line under `nomma-it-app.environment`, overrides any `.env`).
But Postgres only sets its password via `init.sql`/`POSTGRES_PASSWORD` on a **fresh**
volume. A pre-existing `pgdata` volume keeps the password baked at its first init.
If the host already ran this project before, the volume's password will not match the
current hardcoded `DATABASE_URL` password -> auth fails on migration apply.

**Fix (task expects a fresh local DB):** recreate the project's OWN pgdata volume and
initialize Postgres with the exact password the app will use:
```bash
cd /home/liam/Projects/nomma-it-app
pass=$(grep -oP 'postgresql://nomma:\K[^@]+' docker-compose.yml)   # extract DATABASE_URL password
docker compose stop && docker compose rm -f
docker volume rm nomma-it-app_pgdata
POSTGRES_PASSWORD="$pass" docker compose up -d
```
- Shell-exported `POSTGRES_PASSWORD` overrides the `.env` file for compose
  interpolation, so `${POSTGRES_PASSWORD:-changeme}` resolves to the matched password.
- **Never edit `docker-compose.yml`** (repo file) — align the DB password to it instead.

> **Prefer the data-preserving fix when integrity matters.** `docker volume rm
> nomma-it-app_pgdata` DESTROYS the DB. If the user asks to keep/reuse the data (e.g.
> the Caddy overlay task forbids deleting the volume), do NOT recreate it — instead reset
> just the role password in place via the trusted localhost socket:
> `docker exec nomma-it-app-postgres-1 psql -U nomma -d postgres -h 127.0.0.1 -c "ALTER ROLE nomma PASSWORD '<pw>';"`,
> then `docker compose restart nomma-it-app`. Full recipe + the localhost-`trust`
> diagnostic trap in `references/caddy-overlay-local-deploy.md`.

## Don't expose the password in logs/transcripts
The compose `DATABASE_URL` password may display masked as `***` in tool output even
when it is a real value. To confirm whether it is literally `***` vs a real secret
WITHOUT printing it:
```bash
pass=$(grep -oP 'postgresql://nomma:\K[^@]+' docker-compose.yml)
echo "len=${#pass}"                                  # e.g. 30 => real value, not '***'
printf '%s' "$pass" | sha256sum                      # compare vs sha256 of literal '***'
```
Use `sed 's/=.*/=<redacted>/'` / hash-compare when echoing env values.

## Other volumes / cleanup guard
- Remove **only** `<project>_pgdata` (e.g. `nomma-it-app_pgdata`) — the project's own
  volume. Leave other projects' volumes alone (e.g. `nomma-it-app-master_pgdata`
  belongs to a different compose project).

## Iterative update cycle (control-node → homelab host 10.2.1.136)

When uncommitted working-tree changes pass the build gate on the control node and need
to reach the already-running base-compose stack on 10.2.1.136:

1. **Rsync only changed files** to the remote's matching repo checkout:
   `rsync -av --relative /home/liam/Projects/nomma-it-app/./src/Component.tsx ... liam@10.2.1.136:/home/liam/Projects/nomma-it-app/`
   (use `--relative` with the repo-relative prefix to preserve the tree)
2. **Rebuild the app container in place** (preserves pgdata):
   `ssh liam@10.2.1.136 'cd ~/Projects/nomma-it-app && docker compose up -d --build'`
3. **Verify**:
   - `curl -sS -o /dev/null -w "%{http_code}\\n" http://10.2.1.136:443/api/health` → 200
   - `curl -sS http://10.2.1.136:443/ | grep -oE 'assets/index-[A-Za-z0-9_-]+\\.(js|css)'`
   - Compare the hashed asset names against `ls dist/assets/` on the remote (proves the new
     bundle is being served, not a stale image)

**Pitfall:** the deploy write (rsync + compose rebuild) modifies the running stack. Get user
approval before executing — this is not a read-only operation.

## Expected non-fatal log noise (do not chase)
- `[Cache] snipeit_* sync failed: fetch failed` — background cache jobs, non-blocking.
- `(node:...) Warning: NODE_TLS_REJECT_UNAUTHORIZED=0` — from `.env` default.
- Entra real-mode warning when `DEV_MOCK_ENTRA=false` and no creds — expected, acceptable
  for a test.
Only failing to print `Applied N migrations` / `Server running on port 3000` is a real problem.
