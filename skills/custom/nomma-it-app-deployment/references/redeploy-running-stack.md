# Redeploying a code change to the RUNNING local homelab stack (orchestrator flow)

When the Caddy-backed local stack (host 10.2.1.136, `https://it.nomma.tech`) must pick up
working-tree changes — typically a client-only frontend redesign that was left uncommitted
for a separate redeploy — the orchestrator dispatches `devops-engineer` to rebuild in place.

## Why in-place (never `down -v`)
The running stack uses the prod overlay and holds two stateful volumes that MUST be reused:
- `nomma-it-app_pgdata` — the Postgres DB (already migrated; `20260805_add_app_audit_log`,
  consumables, app settings). `down -v` deletes it → data loss.
- `nomma-it-app_caddy_data` — Caddy's internal-CA root + certs. Deleting it forces clients
  to re-trust the CA.

Always `docker compose down` (not `down -v`) for teardown, and for a redeploy prefer
`up -d --build` which recreates only what changed.

## Commands
```bash
cd /home/liam/Projects/nomma-it-app
export SITE_ADDRESS=it.nomma.tech
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build

docker compose ps   # postgres healthy, app up, caddy up; caddy 0.0.0.0:443/80, app internal only
curl -k -sS -o /dev/null -w "%{http_code}\n" https://it.nomma.tech/api/health   # expect 200
```
If the host can't resolve `it.nomma.tech` itself, add `--resolve it.nomma.tech:443:127.0.0.1`.

## The key verification: prove the NEW client is served, not a cached bundle
`docker compose ps` "up" alone does NOT prove the redesign is visible — a stale image or
an HTTP/CDN cache can keep serving the old assets. Because Vite hashes the bundle per build,
verify by fetching the page and matching the served asset names against the current build's
`dist/assets/`:

```bash
# current build's hashed assets
ls dist/assets/
# what is actually being served
curl -k https://it.nomma.tech/ | grep -oE 'assets/index-[A-Za-z0-9_-]+\.(js|css)'
```
If the served HTML names the OLD hash, the redeploy hasn't taken effect (image not recreated /
cached). Report the exact NEW hashed asset names as evidence — not just "container is up."

## Pitfalls observed
- `npm` on this box is profile-pinned to a missing path (`MODULE_NOT_FOUND`), so run all
  verification via `node_modules/.bin/*` (tsc, vite, vitest, eslint) directly, never `npm run`.
- `snipeit_* sync failed: fetch failed` lines in the app logs at startup are the app reaching
  out to the separate Snipe-IT backend — unrelated to Caddy / reverse proxy / TLS, and not fatal.
- The user resolves `it.nomma.tech` → `10.2.1.136` on his OWN PC (hosts/DNS); the LAN resolver
  has no A-record. Do not edit DNS/hosts on the server side.
