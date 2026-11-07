# Docker container log monitoring with fail2ban

Use when fixing an audit finding that recommends fail2ban for a Docker service, or when the user asks to add login-throttle to a containerized app. This pattern pipes container logs to a real file on disk so fail2ban can parse them.

## 1. Discover the exact login-failure log line

Before writing any config, trigger a failed login against the app and capture what Docker logs:

```bash
curl -s -X POST -d 'email=bad@user.com&password=wrong' http://localhost:3000/api/v1/auth/login
# OR trigger from inside the container:
docker logs <container-name> --since 1m | grep -iE '(fail|error|invalid|bad|incorrect|warn)'
```

Common authentication failure patterns from Next.js apps using next-auth:
- `[next-auth][error][CredentialsSignin]`
- `invalid email or password`
- `"login failed"`
- `POST /api/auth/callback/credentials 400`

**Extract the exact timestamped line** that appears on login failure and NOT on success — this becomes the `failregex` filter.

## 2. Create the log pipeline (systemd service)

Since Docker containers write to stdout/stderr (not files), pipe the container's log stream to a file:

```bash
sudo tee /etc/systemd/system/docker-logs-<app>.service << 'SERVICEOF'
[Unit]
Description=Pipe Docker logs for <app> into a file for fail2ban
After=docker.service
Requires=docker.service

[Service]
ExecStart=/bin/bash -c 'docker logs -f --tail 0 <container-name> 2>/dev/null | grep --line-buffered . >> /var/log/<app>/access.log'
Restart=always
RestartSec=5
User=root

[Install]
WantedBy=multi-user.target
SERVICEOF
```

Create the log directory and start:
```bash
sudo mkdir -p /var/log/<app>
sudo systemctl daemon-reload
sudo systemctl enable --now docker-logs-<app>
```

**Verify the log file fills**: `tail -f /var/log/<app>/access.log` and then trigger another failed login.

## 3. Configure fail2ban filter

```bash
sudo tee /etc/fail2ban/filter.d/<app>-login.conf << 'CONFFILE'
[Definition]
datepattern = %%d {^LN-BEG}[^ ]
failregex = ^.*<regex-that-matches-your-exact-failure-line>.*$
ignoreregex =
CONFFILE
```

**Crafting the failregex:**
- Use the exact line discovered in step 1, anchor the part that's present on failures and absent on successes.
- Test with `fail2ban-regex` before enabling: `sudo fail2ban-regex /var/log/<app>/access.log /etc/fail2ban/filter.d/<app>-login.conf`
- Check the `Lines: N matches` count — confirm matches are above zero for your test log lines and zero for a known-good line.
- Adjust `datepattern` if the container's log timestamp format isn't the standard syslog one. `{^LN-BEG}` skips a leading newline. Common date patterns for Docker: `%%Y-%%m-%%dT%%H:%%M:%%S` for ISO 8601, or `{^LN-BEG}` to match at line start.

## 4. Create the jail

```bash
sudo tee /etc/fail2ban/jail.d/<app>-login.local << 'CONFFILE'
[<app>-login]
enabled = true
filter  = <app>-login
logpath = /var/log/<app>/access.log
port    = 3000
maxretry = 5
bantime = 1h
findtime = 10m
action  = iptables-allports[name=<app>]
ignoreip = <your-lan-subnet>  # e.g. 10.2.1.0/24 192.168.1.0/24 — never ban internal admins
CONFFILE
```

**`ignoreip` is critical** — your own LAN subnets must be in it, or a bad regex from testing can lock you out.

## 5. Enable and test

```bash
sudo fail2ban-client reload
sudo fail2ban-client status <app>-login
# Verify: now trigger a few failures and confirm the ban count increases
# Use `sudo fail2ban-client set <app>-login unbanip <ip>` for any accidental ban
```

**Test safely:**
- `fail2ban-regex` tests the REGEX without banning anyone. Use this before enabling.
- After enabling, test with a known test user/password from an `ignoreip`-covered IP so you won't ban yourself.
- Check the jail log: `sudo tail /var/log/fail2ban.log` for `[<app>-login] Ban <IP>` lines.

## Pitfalls

- **Container name** — a restart may change the short container name if `--name` is not set in compose. Use a fixed name or the compose service name pattern `<service>-1`.
- **grep --line-buffered** — required to force grep to emit lines immediately, not buffer them. Without it the log file updates in batches of ~8KB.
- **File rotation** — add a logrotate config (see body section). The systemd service auto-reconnects after rotation because `docker logs -f` will EOF, systemd restarts it, and the new file starts fresh.
- **Only the externally-facing container** needs a fail2ban jail. Do not set up per-container jails for internal-only services (DB, search, cache).
- **Add the current session IP to `ignoreip`** before testing if it is not already in your LAN ranges.
