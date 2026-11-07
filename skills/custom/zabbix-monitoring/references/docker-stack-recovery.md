# Zabbix Docker Stack Recovery

Recover a crashed Zabbix Docker stack — DB disk full, containers died out of order, no port mappings, wrong restart policy.

## Diagnosis

### 1. Check if containers exist and their state

```bash
docker ps -a --filter name=zbx --format 'table {{.Names}}\t{{.Status}}'
```

Look for:
- `Exited (255) N days ago` — crash from a fatal error (disk full, DB unreachable)
- Missing entries — container was removed and never recreated

### 2. Check if ports are actually mapped

```bash
docker ps --filter name=zbx-web --format '{{.Names}}: {{.Ports}}'
```

Empty output = no host port binding. The web frontend runs internally on port **8080** (check with `docker inspect zbx-web --format '{{json .Config.ExposedPorts}}'`), but nothing maps to the host.

### 3. Diagnose a DB crash

Check MariaDB logs for disk-full errors:

```bash
docker logs zbx-mariadb | grep -i "table.*full\|error 28\|No space left"
```

Key indicators:
```
[ERROR] InnoDB: preallocating N bytes for file ./zabbix/trends.ibd failed with error 28
[ERROR] mariadbd: The table 'trends' is full
```

Exit code 255 with these messages means the DB hit `ENOSPC` during a write. The `trends` and `trends_uint` tables are the first to fill because they accumulate hourly rollups.

Check if disk space has since been freed:

```bash
df -h /
```

### 4. Check Zabbix server DB connection

```bash
docker logs zbx-server | grep -i "Z3005\|table.*full\|cannot connect"
```

After the DB crash, the server logs will show `Z3005` query-failed errors on the same tables.

### 5. Verify DB is actually functional (after restart)

```bash
docker exec zbx-mariadb mariadb -uzabbix -pzabbix zabbix -e "SELECT COUNT(*) FROM trends;"
```

Should return a row count (not an error), confirming the tables are accessible.

## Recovery Sequence

Always restart in this order — Zabbix is strictly order-dependent:

### Step 1: Start MariaDB first

```bash
docker start zbx-mariadb
```

Wait ~10 seconds, verify it stays up:

```bash
docker ps --filter name=zbx-mariadb --format '{{.Names}}: {{.Status}}'
```

### Step 2: Start Zabbix server second

```bash
docker start zbx-server
```

Wait ~20 seconds, check logs for fresh timestamps:

```bash
docker logs --tail 5 zbx-server
```

Look for today's date in timestamps (e.g., `20260724:231114`). The old crash logs will still be visible but new "thread started [discovery worker]" lines confirm the server is alive.

### Step 3: Recreate the web frontend with proper port mapping

If `zbx-web` has no host port mapping or the wrong restart policy, remove and recreate it:

```bash
# Stop and remove the old container
docker rm -f zbx-web

# Recreate with port mapping + restart policy
docker run -d \
  --name zbx-web \
  --network <network-name> \
  --publish 9120:8080 \
  --restart unless-stopped \
  --env ZBX_SERVER_HOST=zbx-server \
  --env DB_SERVER_HOST=zbx-mariadb \
  --env MYSQL_DATABASE=zabbix \
  --env MYSQL_USER=zabbix \
  --env MYSQL_PASSWORD=zabbix \
  --env MYSQL_ROOT_PASSWORD=root \
  --env PHP_TZ=UTC \
  zabbix/zabbix-web-nginx-mysql:ubuntu-7.4-latest
```

Key details:
- Internal port is **8080** (HTTP). Also exposes **8443** (HTTPS) but that's unconfigured by default.
- The `--restart unless-stopped` prevents overnight crashes from leaving the frontend down.
- Get the network name from: `docker inspect zbx-web --format '{{.HostConfig.NetworkMode}}'` (before you remove it).
- Match env vars from the original container: `docker inspect zbx-web --format '{{json .Config.Env}}'`

### Step 4: Verify everything

```bash
# All three containers healthy
docker ps --filter name=zbx --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'

# Dashboard responds
curl -sSo /dev/null -w "HTTP %{http_code}\n" http://<host-ip>:9120/
```

## Prevention

### 1. Set `--restart unless-stopped`

The default `--restart no` means a container crash stays dead until manually restarted. All three containers should use `--restart unless-stopped` so the host's Docker daemon reaps them automatically.

### 2. Monitor Docker disk usage

Zabbix itself should monitor its Docker host's disk:

```bash
docker system df
```

Key reclaimable area: **Build cache** — run `docker buildx prune -f` periodically via cron.

### 3. Set up Zabbix DB housekeeping

Ensure Zabbix's internal housekeeping (`Administration → Housekeeping`) is configured to prune trends/history before they consume all disk space. The default retention of 365d for trends + 90d for history can outgrow the available volume.

### 4. Use docker-compose for the stack

Individual `docker run` commands lack portability and make recovery harder. A `docker-compose.yml` version would:
- Declare all env vars in one place
- Define the restart policy once
- Set port mappings explicitly
- Allow `docker compose up -d` for one-command recovery

## Zabbix Web Container Reference

| Property | Value |
|----------|-------|
| Image | `zabbix/zabbix-web-nginx-mysql:ubuntu-7.4-latest` |
| Internal HTTP port | **8080** |
| Internal HTTPS port | **8443** |
| Suggested host port | **9120** (or 80/443 behind a reverse proxy) |
| Network | Custom bridge (same as server + DB) |
| Health check | Built-in, visible as `(healthy)` in status |
| DB env vars | `ZBX_SERVER_HOST`, `DB_SERVER_HOST`, `MYSQL_DATABASE`, `MYSQL_USER`, `MYSQL_PASSWORD` |