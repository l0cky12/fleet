## Proxmox LXC Docker Build — Approved Spec Pattern

Creating a disposable or permanent LXC for running Docker Compose apps on the homelab PVE node (192.168.1.123, pve-manager 9.2.3).

### Resource envelope (user-approved standard micro-service profile)

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| RAM | 2048 MB | Fits most single-app Compose stacks |
| Swap | 512 MB | Emergency cushion only |
| Cores | 2 | Single Docker host + one app |
| Rootfs | 8 GB on `local-lvm` | Thin-provisioned; expandable |
| Type | Unprivileged | Security boundary — no root-on-host |
| Features | `nesting=1` | Required for Docker (overlay FS inside CT) |
| Network | DHCP on vmbr0, or static 192.168.1.x | Node LAN is 192.168.1.0/24 |
| Template | Debian 13 (trixie), fallback Debian 12 | Check `pveam available \| grep debian-13` |

### Creation sequence

```bash
# 1. Pick the next free CTID (check pct list + qm list)
NEXT=$(pvesh get /cluster/nextid)

# 2. Download template if missing
pveam update
TEMPLATE=$(pveam available | grep -m1 debian-13 | awk '{print $2}' || echo "debian-12-standard")
pveam download local-lvm $TEMPLATE

# 3. Create the container
pct create $NEXT local-lvm:vztmpl/$TEMPLATE \
  --hostname snipeit --storage local-lvm --rootfs 8 \
  --cores 2 --memory 2048 --swap 512 \
  --unprivileged 1 --features nesting=1 \
  --net0 name=eth0,bridge=vmbr0,ip=dhcp \
  --password '<temporary-root-password>' \
  --ssh-public-keys /root/.ssh/authorized_keys

# 4. Start and install Docker
pct start $NEXT
CT_IP=$(pct exec $NEXT -- hostname -I | awk '{print $1}')

# Inside the CT (via pct exec or ssh):
apt update && apt install -y curl docker.io docker-compose-v2 \
  || apt install -y curl docker.io   # Debian 13 has compose built into docker.io

# 5. Deploy app via docker compose
# (see specific app's compose file and env vars)
```

### Alternative: setup-script push pattern for bulk configuration

For new containers that need user setup, security baseline, tools, and firewall — write a single bash script instead of executing multiple `pct exec` commands:

1. Write `setup.sh` on your agent workspace
2. `scp setup.sh root@<PVE>:/tmp/setup.sh`
3. `pct push <CTID> /tmp/setup.sh /root/setup.sh --perms 755`
4. `pct exec <CTID> -- bash /root/setup.sh`

`pct push` copies FROM the PVE host filesystem — the script must first be on the PVE host (via `scp`, not directly to the container). One script with `set -euo pipefail` is easier to review, debug, and re-run than a chain of individual `pct exec` calls. The `--perms 755` ensures the pushed file is executable.

### Post-creation checks

- `pct config $NEXT` — verify storage, cores, memory, features all match spec
- `curl -sI http://$CT_IP:8080` — verify the UI answers
- `docker compose down && docker compose up -d` — verify data persists across restart
- `ss -ltnp` inside CT — verify the expected process owns the expected port

### Post-compose-up application validation

After docker compose up -d succeeds, run these checks before declaring the app ready:

1. **Check the image's entrypoint for env var expectations.** Many images read from a `.env` template internally but are overridden by real ENV vars. Inspect `/startup.sh`, `/docker-entrypoint.sh`, or `CMD` in `docker inspect` for the actual env vars consumed. Don't trust README alone — the image may expect legacy/compat vars (`MYSQL_PORT_3306_TCP_ADDR`, `DB_*`, etc.) alongside modern ones. If you see `$`-style template vars in the entrypoint (`${MYSQL_PORT_3306_TCP_ADDR}`), those must be set as real env vars or in the compose file — they will NOT resolve from a `.env.example`.

2. **Handle DB startup race.** After the first `docker compose up -d`, the app may fail to connect to the database because MariaDB/PostgreSQL is still initializing. Check logs: `docker compose logs <app> | grep -i "connection refused\|getaddrinfo"`. If the DB connection failed, wait 15-20s and retry: `docker compose restart <app>`. Then run migrations once the DB is accepting connections.

3. **Run app-specific migrations and seeding.** After the DB is stable:
   ```
   docker exec <app> php artisan migrate --force 2>&1 | tail -3
   docker exec <app> php artisan db:seed --force 2>&1 | tail -5
   ```
   Note the exact artisan/CLI syntax — `--seed=<name>` may not exist; prefer `db:seed --force` or `db:seed --class=<Fully\Qualified\Seeder> --force`. Verify the seeder is idempotent (designed to be re-run): check if the seeder truncates and re-creates.

4. **Verify with a real login/API call, not just HTTP status.** A 200/302 on the login page only proves the server responds. Extract a CSRF token (if applicable) and POST a real login:
   ```bash
   JAR=$(mktemp)
   TOK=$(curl -s -c $JAR http://$IP/login | grep -oP 'name="_token" value="\K[^"]+')
   curl -s -b $JAR -c $JAR -X POST http://$IP/login \
     -d "_token=$TOK&username=admin&password=$PASSWD" \
     -H "Content-Type: application/x-www-form-urlencoded"
   curl -s -b $JAR http://$IP/ | grep -c "Dashboard\|Asset"
   ```

5. **Discover default credentials from seeders/factories.** Search the application source for factory password hashes and seeder usernames:
   ```
   grep -rn "password\|admin\|firstAdmin\|superuser" /path/to/factories/ 2>/dev/null | grep -i "password\|hash"
   ```
   The factory default hash (e.g. `$2y$10$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi`) corresponds to the plaintext `password`.

6. **Restart-proof.** `docker compose down && docker compose up -d`, wait for readiness, then re-run steps 4-5 to confirm data persistence.

### Pitfalls

- **`~/.ssh` in variable assignment.** Within a script, `SSH='ssh -i ~/.ssh/key'` keeps the tilde literal because of single quotes — SSH then looks for a file literally named `~/.ssh/key`. Use `"$HOME/.ssh/key"` inside the script or double-quote the variable body.
- **Debian 13 compose package.** Debian 13 (trixie) ships `docker compose` plugin built into `docker.io`. The `docker-compose-v2` package does NOT exist. On Debian 12, install `docker-compose-v2` separately.
- **Thin pool pressure.** `df` may show free space while the thin pool is near capacity. Always check `pvs / lvs` for the actual thin pool usage before creating a new volume.
- **Docker port visibility from outside LXC.** Ports published by Docker inside an unprivileged LXC may not be reachable from the LAN — see `references/docker-proxmox-lxc-networking.md` for diagnostics and fixes.
- **Authorized SSH key injection.** `pct create --ssh-public-keys` only works if the file path is readable. On a headless node, prefer `pct push` after creation, or set a temp root password and connect via SSH with `ssh-copy-id`.
- **`--ssh-public-keys` seeds PVE root's keys, not your agent key.** `pct create --ssh-public-keys /root/.ssh/authorized_keys` copies the PVE host's root authorized_keys file into the new container's root account. The container's root becomes reachable with the same identity as PVE root — disclose this.
- **Bridge subnet ≠ assumed network.** The PVE bridge (vmbr0) serves whatever subnet it is configured with. Do not assign an IP from a remembered subnet (e.g., 10.2.1.x) without reading `/etc/network/interfaces` on the PVE host first. The bridge's own address and gateway define the container's usable LAN.
- **IP conflict check before creating.** `ping -c1 -W1 <proposed-IP>` before assigning a static IP. An unannounced conflict produces a silently broken container (no SSH, no network — debuggable only via `pct console`).
- **Fail2ban on Debian 13 — backend=systemd required.** Debian 13's rsyslog (when present) does not log auth events to `/var/log/auth.log` by default. Without `backend = systemd` in `/etc/fail2ban/jail.local`, the sshd jail silently tracks nothing. Always set `[sshd] enabled = true, backend = systemd`.
- **Password-change script for bootstrap credentials.** After setting temporary passwords (`--password` or `chpasswd`), leave an interactive `change-passwords.sh` script in the user's home dir that prompts for root + user new passwords. This gives the user a clean rotation path without starting over.

### Baseline Post-Creation Configuration

After the LXC is running, apply this approved baseline before deploying any service. This is the user's standing preference for ALL service-hosting LXCs on the homelab PVE node (10.2.1.x LAN).

```bash
# 1. Common toolset (one line — never add speculative tools)
#    For Docker-heavy LXCs, add: nmap ethtool nethogs iftop
apt install -y jq curl neovim btop git mtr-tiny tcpdump dnsutils \
  netcat-openbsd net-tools traceroute fail2ban ufw auditd \
  unattended-upgrades

# 2. liam user (sudo, temp password, SSH key from GitHub)
useradd -m -s /bin/bash -G sudo liam
echo 'liam:password' | chpasswd
# Fetch public key from GitHub (user's key server)
mkdir -p ~liam/.ssh && chmod 700 ~liam/.ssh
curl -fsSL https://github.com/l0cky12.keys > ~liam/.ssh/authorized_keys
chmod 600 ~liam/.ssh/authorized_keys && chown -R liam:liam ~liam/.ssh

# 2a. Password-change script — user rotates bootstrap creds on first login
cat > ~liam/change-passwords.sh <<'SCRIPTEOF'
#!/bin/bash
# Interactive: sets new passwords for root and liam
set -euo pipefail
prompt_pw() {
  local user=$1
  read -rsp "New $user password: " p1; echo
  read -rsp "Confirm $user password: " p2; echo
  [ "$p1" = "$p2" ] || { echo "Mismatch, aborting."; return 1; }
  echo "$user:$p1" | chpasswd
}
prompt_pw root
prompt_pw liam
echo "Both passwords updated."
SCRIPTEOF
chmod 700 ~liam/change-passwords.sh && chown liam:liam ~liam/change-passwords.sh

# 3. UFW baseline — deny incoming, allow outgoing + SSH only
ufw default deny incoming
ufw default allow outgoing
ufw allow 22/tcp
ufw --force enable

# 4. fail2ban — SSH jail only, defaults (5 tries, 10 min ban)
#    Debian 13 requirement: backend=systemd (no /var/log/auth.log by default)
mkdir -p /etc/fail2ban
cat > /etc/fail2ban/jail.local <<'EOF'
[DEFAULT]
bantime  = 10m
maxretry = 5
[sshd]
enabled = true
backend = systemd
EOF
systemctl enable --now fail2ban

# 5. auditd — install enables by default in Debian 13
#    Note: fails to start under PVE kernel (no CONFIG_AUDIT) or unprivileged
#    LXC (no CAP_AUDIT_CONTROL). Install anyway — activates on standard kernel.
systemctl enable --now auditd || true

# 6. unattended-upgrades
systemctl enable --now unattended-upgrades

# 7. Verify reachability and hardening
ufw status verbose
fail2ban-client status sshd
auditctl -s | grep enabled
```

**Do NOT install:** Tailscale (handled separately per host), Zabbix/Wazuh agents (installed only when the box runs a monitored service, never at baseline).

**Pitfall — Debian 13 auditd on Proxmox kernel:** PVE kernels lack `CONFIG_AUDIT`. Install and enable auditd anyway — the config activates when a standard kernel is booted. The service will fail to start under the PVE kernel; this is expected and harmless.

**Pitfall — ask before assuming:** When the user says "set up a Debian container," do not infer the machine's role from the most recent conversation context. Ask what role it serves first (service host, agent runner, monitoring node, etc.). The baseline toolset and configuration differ per role. This rule is in the parent skill's Phase 0.

### Order of delegation for subagent builds

1. Preflight the PVE host (pveversion, pvesm status, thin pool check, existing CT list)
2. Create LXC with the resource envelope above
3. Start CT, get IP, install Docker
4. Write and deploy the app's compose file (include `--restart unless-stopped`)
5. Seed demo data or run migrations
6. Verify: curl the UI, check container stays up after restart, report IP + credentials
