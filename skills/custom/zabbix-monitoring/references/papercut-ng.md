# PaperCut NG Monitoring

Used with the `zabbix-monitoring` skill for PaperCut print server monitoring packs.

## Server

- PaperCut NG Application Server (Linux or Windows)
- Print Deploy module (add-on, creates its own folder structure)
- Internal (H2) database by default — no separate database process to monitor

## Key Ports

| Port | Purpose | Protocol |
|------|---------|----------|
| 9191 | PaperCut HTTP web interface | TCP |
| 9192 | PaperCut HTTPS web interface | TCP |
| 9195 | PaperCut internal HTTPS (application access) | TCP |
| 9174 | Print Deploy client communication | TCP |

## Key Services

- PaperCut Application Server (`papercut` systemd unit on Linux)
- PaperCut Print Provider (`papercut-provider` systemd unit on Linux)
- CUPS printing service (on Linux)
- **No separate database service** when using Internal H2 database (`database.type=Internal`)

## Application Health Checks

### Via PaperCut's `server-command` CLI (preferred — no auth needed)

```bash
# General health check
server-command health-check

# System status (pool utilisation, queue depth, etc.)
server-command get-system-status

# Licensing
server-command get-license-info

# List all printers
server-command list-printers

# Get detailed printer status (online/offline, toner, errors)
server-command get-printer-details <printer-name>

# List site servers
server-command list-site-servers

# Recent print jobs
server-command get-recent-print-jobs
```

The `server-command` binary is located at:
- Linux: `/home/papercut/server/bin/linux/server-command`
- Windows: `C:\Program Files\PaperCut\server\bin\win\server-command.bat`

### Via web API (fallback)

PaperCut exposes a JSON health API on port 9191:

```bash
curl -sf http://localhost:9191/api/health
curl -sf http://localhost:9191/api/health/database
```

## What to Monitor

### 1. Application Server
- Is the PaperCut Application Server process running? (check via `systemctl is-active papercut` or `pgrep -f PaperCut.ApplicationServer`)
- Is it responding to HTTP requests on port 9191/9192?
- Is the database connection healthy?

### 2. Database Connection Pool
- Monitor pool utilisation — warn at 80%, critical at 90%
- Can be checked via `server-command get-system-status` or the `/api/health/database?detail=true` endpoint

### 3. Licensing
- Check for invalid/expired licenses via `server-command get-license-info`
- PaperCut licenses are time-bombed — warn before expiry (30 days, 7 days)

### 4. Site Servers
- If using Site Servers, monitor their online/offline status via `server-command list-site-servers`
- An offline site server means remote locations can't print

### 5. Print Deploy (port 9174)
- TCP connectivity check on port 9174
- Print Deploy client communication health

### 6. Printer Health
- Per-printer online/offline state via `server-command get-printer-details <printer>`
- Toner/consumable levels (low toner → warning, out of toner → escalated)
- Printer errors / fault states (jam, door open, service required)
- Recent print activity — warn if no jobs submitted in last hour (stale queue)

### 7. System Health
- Disk space on the PaperCut server (warn <20% free, critical <10%)
- Memory and CPU usage

## Three-Script Architecture

For PaperCut monitoring, split scripts by domain — not everything in one file:

| Script | Checks | Zabbix keys |
|--------|--------|-------------|
| `papercut_health.sh` | App server, DB connection, DB pool %, license validity, license expiry, offline site servers, disk usage | `papercut.appserver.status`, `papercut.db.connection`, `papercut.db.pool`, `papercut.license.valid`, `papercut.license.expiry`, `papercut.siteservers.offline`, `papercut.disk.root.pused`, `papercut.disk.home.pused` |
| `papercut_printers.sh` | Total printers, online, offline, low toner, errors | `papercut.printers.total`, `papercut.printers.online`, `papercut.printers.offline`, `papercut.printers.toner_low`, `papercut.printers.errors` |
| `papercut_activity.sh` | Minutes since last job, jobs in last hour, jobs in last day | `papercut.activity.minutes_since`, `papercut.activity.jobs_last_hour`, `papercut.activity.jobs_last_day` |

Each script uses a single-argument dispatch pattern:

```bash
case "${1:-help}" in
    appserver)      check_appserver ;;
    db_connection)  check_db_connection ;;
    # ...
    *)
        echo "UNKNOWN_CHECK: $1"
        exit 1
        ;;
esac
```

## Zabbix Template Structure

When building the Zabbix template, structure items and triggers as follows:

### Items (20 total for a complete pack)

| Category | Count | Key pattern |
|----------|-------|-------------|
| Port checks | 4 | `net.tcp.service[tcp,,<port>]` |
| Core services | 1 | `papercut.appserver.status` |
| Database | 2 | `papercut.db.connection`, `papercut.db.pool` |
| Licensing | 2 | `papercut.license.valid`, `papercut.license.expiry` |
| Site servers | 1 | `papercut.siteservers.offline` |
| Disk | 2 | `papercut.disk.root.pused`, `papercut.disk.home.pused` |
| Printers | 5 | `papercut.printers.total`, `.online`, `.offline`, `.toner_low`, `.errors` |
| Activity | 3 | `papercut.activity.minutes_since`, `.jobs_last_hour`, `.jobs_last_day` |

### Trigger thresholds

| Check | WARNING | HIGH | DISASTER |
|-------|---------|------|----------|
| App Server | — | — | 0 (stopped) |
| DB Connection | — | 0 (lost) | — |
| DB Pool | >80% | >90% | — |
| License | ≤30 days | ≤7 days | — |
| License invalid | — | 0 (invalid) | — |
| Site server offline | >0 | — | — |
| Disk used | >80% | >90% | — |
| Printers offline | >0 | — | — |
| Low toner | >0 | — | — |
| Printer errors | — | >0 | — |
| No print activity | >60 min | >180 min | — |

## Deployment Script Pattern

Every PaperCut monitoring pack should include a `setup.sh` that runs on the server:

```bash
# Example flow
setup.sh
├── Install Zabbix Agent 2 if missing
├── Configure zabbix_agent2.conf (Server, ServerActive, Hostname)
├── Deploy scripts to /usr/local/bin/
├── Deploy agent config to /etc/zabbix/zabbix_agent2.d/
├── Configure sudoers (NOPASSWD for zabbix user)
├── Restart + enable zabbix-agent2
├── Run verification tests
└── Print next steps
```

See the [NOMMA-ZABBIX PaperCut pack](https://github.com/l0cky12/NOMMA-ZABBIX/tree/main/papercut) for a complete working example.

## Print Deploy Public Key

When deploying Print Deploy clients via Intune, the public key is the **content** of the `updater.pub` file, not the filename:

```
# File: providers/print-deploy/linux-x64/data/updater.pub
# Content (example):
mYOSHLEccGJQCe5VD/71SAA/SV4HFg6BfIPP45lj+Cs=
```

The key is used in the Intune install command:
```
server_host=<papercut_hostname> updater_public_key=<content_of_updater.pub>
```

For Print Deploy v1.10.4437+, the key is also appended to the installer filename for convenience.

## File Locations

| Item | Linux path | Windows path |
|------|-----------|-------------|
| Application data | `/home/papercut/` | `C:\Program Files\PaperCut\` |
| server-command | `/home/papercut/server/bin/linux/server-command` | `C:\Program Files\PaperCut\server\bin\win\server-command.bat` |
| Print Deploy module | `providers/print-deploy/linux-x64/data/` | `providers\print-deploy\win\data\` |
| updater.pub | `providers/print-deploy/linux-x64/data/updater.pub` | `providers\print-deploy\win\data\updater.pub` |

## Nginx Proxy Manager Notes

When proxying PaperCut through Nginx Proxy Manager:

- PaperCut defaults to HTTPS on port 9174 (Print Deploy). If NPM is set to "HTTP Only" but PaperCut serves HTTPS, the proxy will fail with garbled responses.
- Use a standard **Proxy Host** (HTTP/HTTPS reverse proxy) for the web interface (ports 9191/9192), not a raw TCP stream. TCP streams don't understand HTTP and are only appropriate for SSH tunneling, not web proxying.
- For Print Deploy (port 9174), a TCP stream may be appropriate since Print Deploy uses its own protocol over TCP.