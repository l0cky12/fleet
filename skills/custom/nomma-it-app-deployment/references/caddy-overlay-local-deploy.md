# Caddy overlay local deploy (homelab host serves a hostname)

When Liam wants the app reachable by **hostname over HTTPS** (e.g. `https://it.nomma.tech`)
from his LAN — not the raw `http://<ip>:443` URL of the base-compose test — bring up the
**prod overlay on the homelab host** so the `caddy` service fronts it. This is a LOCAL test
deploy on `10.2.1.136`; it is NOT the NOMMA prod host `10.1.0.112` (which uses the Ansible
playbook + vault). Same repo: `/home/liam/Projects/nomma-it-app` (branch `master`, e.g. `e5137f8`).

## What the overlay does
`docker-compose.prod.yml` (combined with base):
- Adds `caddy:2-alpine` mapping `80:80` and `443:443`, `SITE_ADDRESS` via `$SITE_ADDRESS`
  (default `it.nomma.tech`). `deploy/Caddyfile` uses `{$SITE_ADDRESS}` with `tls internal`
  (Caddy's own internal CA → self-signed cert).
- Overrides app + postgres host port maps to `[]` — they become reachable ONLY inside the
  compose network via Caddy's `reverse_proxy nomma-it-app:3000`.

## Flow
```bash
cd /home/liam/Projects/nomma-it-app
# 1. verify current stack
docker compose ps
# 2. tear down WITHOUT deleting volumes (NEVER `down -v` — preserves user's pgdata + applied migrations)
docker compose down
# 3. bring up the overlay, pinning the site address
export SITE_ADDRESS=it.nomma.tech
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build
```
Reuse the SAME local project `pgdata` volume so the DB (with `app_audit_log`, consumables,
app-settings migrations already applied) is not recreated. Base-compose teardown followed by
overlay-up keeps the volume; only `down -v` would destroy it.

## Verify
```bash
docker compose ps            # postgres healthy, nomma-it-app up, caddy up
ss -ltnp | grep -E ':(80|443)\b'   # caddy on 0.0.0.0:443 (+80); app no longer host-bound
curl -k -sS -o /dev/null -w "%{http_code}\n" https://it.nomma.tech/api/health   # 200
# if this box can't resolve it.nomma.tech (usual case — no A-record):
curl -k -sS -o /dev/null -w "%{http_code}\n" --resolve it.nomma.tech:443:127.0.0.1 https://it.nomma.tech/api/health   # 200
docker compose -f docker-compose.yml -f docker-compose.prod.yml logs --tail=40 caddy
```
`-k` is required because of Caddy's internal self-signed CA.

**Pitfall — `--resolve` is the correct local check; plain `localhost` is NOT.**
Caddy's site block is `{$SITE_ADDRESS}` = `it.nomma.tech`, so it only answers the `it.nomma.tech`
SNI. `curl -k https://localhost/api/health` fails with `tlsv1 alert internal error` (no vhost for
the `localhost` SNI) and is a red herring. To hit the local endpoint with a working vhost, resolve
the real hostname to loopback: `curl -k --resolve it.nomma.tech:443:127.0.0.1 https://it.nomma.tech/api/health`.
Also use `docker compose -f docker-compose.yml -f docker-compose.prod.yml logs …` — plain
`docker compose logs caddy` (base file only) errors `no such service: caddy`.

## Gotchas
- **Name resolution is a false assumption.** `it.nomma.tech` has NO A-record on the homelab
  resolver (`Pi-hole/Unbound 10.2.1.50`/`10.2.1.1` returns "No answer"). Caddy will still serve
  the hostname, but a browser can't reach it by name until the device resolves it. Liam already
  points his browsing PC at `10.2.1.136` (via his own DNS/hosts) — do NOT edit the Pi-hole /
  Unbound / /etc/hosts yourself; that's a config change on his network needing approval.
- **Always give the explicit scheme.** Port 443 makes browsers default to `https`; with
  internal TLS they'll still hit a cert warning first time (trust Caddy's internal CA at
  `caddy_data` volume `/data/caddy/pki/authorities/local/root.crt`, or accept the warning).
- Port 80 also belongs to Caddy now — if the base-compose app was still bound to host 443,
  `down` first or you get a port conflict.
- Leave the stack running (`docker compose up -d`), don't `down` at the end.
- This is a local/temp instance. It does NOT touch `it.nomma.tech` served from NOMMA prod, and
  does NOT push the git commit — that still needs the `github-work` SSH alias (see SKILL.md).

## App crash-loops `password authentication failed for user "nomma"` (reused volume)
Symptom: postgres is healthy, caddy is up, but `nomma-it-app` shows `Restarting (1)` with
`Migration … SQL failed: password authentication failed for user "nomma"`. When you reuse an
existing `pgdata` volume, the role password baked in at volume-init time can differ from what the
current `.env`/compose `DATABASE_URL` (interpolates `${POSTGRES_PASSWORD:-changeme}`) supplies —
Postgres only SETS the password on a FRESH volume, so the env value is ignored on restart.

**Diagnosis trap — test over the compose network, not `localhost`.** The base postgres image's
`pg_hba.conf` has `trust` on loopback (`127.0.0.1/32`, `::1/128`) but `scram-sha-256` for the
network interface. So `psql -h localhost -U nomma …` succeeds with ANY password and looks fine;
only `psql -U nomma -h postgres …` (the compose-network name, resolving to the container IP,
scram path) actually validates the credential. If that fails for both `changeme` AND the `.env`
value, the volume's stored password matches neither → reset it.

**Fix — reset the role password in place, never drop the volume.** The superuser role is
`nomma` (from `POSTGRES_USER: nomma`, NOT `postgres` — `ALTER ROLE` as `postgres` errors
`role "postgres" does not exist`). Via the trusted localhost socket:
```bash
pw=$(grep -E '^POSTGRES_PASSWORD=' .env | cut -d= -f2-)
docker exec nomma-it-app-postgres-1 psql -U nomma -d postgres -h 127.0.0.1 \
  -c "ALTER ROLE nomma PASSWORD '$pw';"
docker compose restart nomma-it-app
# confirm over the NETWORK auth path (scram), not localhost:
docker exec -e PGPASSWORD="$pw" nomma-it-app-postgres-1 psql -U nomma -d nomma -h postgres -c "SELECT 'auth-ok';"
```
This preserves ALL data/migrations in the same `pgdata` volume — no `down -v`, no recreation.
(Handle the password in a shell var / masked display; don't print it in a report.)
