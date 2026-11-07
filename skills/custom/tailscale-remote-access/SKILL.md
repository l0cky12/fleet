---
name: tailscale-remote-access
title: Tailscale Remote Access to Self-Hosted Services
description: "Reach self-hosted services remotely via Tailscale."
version: 1.0.0
author: hermes-orchestrator
license: MIT
metadata:
  hermes:
    tags: [devops, tailscale, networking, remote-access, homelab]
    related_skills: [docker-obsidian-web-desktop, browser-desktop-containers]
---

# Tailscale Remote Access

## When to Use

Use when the user wants to reach a self-hosted service (Obsidian webtop, dashboards, web apps, homelab UIs) from outside the LAN, or asks to "install Tailscale" / "access X remotely". Tailscale is the preferred path for private, encrypted remote access with no public port exposure.

## Liam's standing workflow preference (applies to ALL infra changes)

- Liam runs infrastructure changes HIMSELF. Deliver **copy-pasteable commands**; do not install/restart services on his behalf.
- Always start read-only discovery first (check what's already running, distro, network facts) BEFORE proposing anything.
- Get explicit approval for any state-changing action (install, package, service enable, port change) before routing work.
- When he says "hold off / just give me commands", stop and provide the exact commands, no execution.

## The core pitfall: LXC containers have no /dev/net/tun

Containers (LXC on Proxmox, unprivileged) generally lack `/dev/net/tun`. Tailscale's default kernel mode will fail. Check first:

```bash
ls -la /dev/net/tun   # "No such file or directory" = no TUN → must use userspace
```

**Fix (recommended):** run `tailscaled` with `--tun=userspace-networking`. Lower throughput than kernel mode, but fine for note-taking/UI services.

### Crash-loop troubleshooting

If tailscaled was already installed and is failing to start:

1. **Diagnose with journalctl:**
   ```bash
   sudo journalctl -u tailscaled -n 30 --no-pager
   ```
   Look for these signals:
   - `CreateTUN("tailscale0") failed; /dev/net/tun does not exist`
   - `wgengine.NewUserspaceEngine(tun "tailscale0") error`
   - `Failed with result 'exit-code'` — the restart counter climbs until `Start request repeated too quickly` kills it

2. **Verify TUN support exists**, even if the device node is missing:
   ```bash
   grep 200 /proc/misc   # "200 tun" means the kernel supports it
   ```

3. **Two fix paths:**

   | Path | When | Performance | Persistence |
   |------|------|-------------|-------------|
   | Userspace networking | Any LXC | Adequate for GUI/API services | Edit systemd unit `ExecStart` to add `--tun=userspace-networking` |
   | Create /dev/net/tun (kernel mode) | Host-side Proxmox access available | Full kernel throughput | Proxmox host bind-mount or rc.local |

   **Path A — Userspace networking (no device needed):**
   ```bash
   sudo sed -i 's|^ExecStart=/usr/sbin/tailscaled$|ExecStart=/usr/sbin/tailscaled --tun=userspace-networking|' /lib/systemd/system/tailscaled.service
   sudo systemctl daemon-reload
   sudo systemctl restart tailscaled
   ```

   **Path B — Create /dev/net/tun (kernel mode, better performance):**
   ```bash
   sudo mkdir -p /dev/net
   sudo mknod /dev/net/tun c 10 200
   sudo chmod 664 /dev/net/tun
   sudo systemctl restart tailscaled
   ```

4. **Make the device node persist:**
   - **Container-local approach (rc.local):**
     ```bash
     sudo tee /etc/rc.local > /dev/null <<'EOF'
     #!/bin/sh
     [ -c /dev/net/tun ] || (mkdir -p /dev/net && mknod /dev/net/tun c 10 200 && chmod 664 /dev/net/tun)
     exit 0
     EOF
     sudo chmod +x /etc/rc.local
     sudo systemctl enable rc-local 2>/dev/null || true
     ```
   - **Proxmox host-side approach (bind-mount, survives reboot):**
     On the PVE host (replace `XXX` with the container ID):
     ```bash
     echo "lxc.mount.entry: /dev/net/tun dev/net/tun none bind,create=file" >> /etc/pve/lxc/XXX.conf
     pct reboot XXX
     ```
     This bind-mounts the host's real `/dev/net/tun` into the container — no rc.local needed.

## Install + join (Debian/Ubuntu LXC)

```bash
curl -fsSL https://tailscale.com/install.sh | sh
tailscale version   # verify install

# userspace networking — REQUIRED when no /dev/net/tun
sudo tailscaled --tun=userspace-networking &
sudo tailscale up --authkey=YOUR_KEY --advertise-tags=tag:servers --hostname=my-service
```

- `--advertise-tags` must be an ACL tag your tailnet permits (e.g. `tag:servers`, `tag:it`). Confirm it's allowed in the admin console ACL before generating the key.
- Persistence: on Debian prefer `systemctl enable --now tailscaled`; in userspace mode the `&` approach works for ephemeral shells but a systemd unit is the durable choice.

## Verify + reach the service

```bash
tailscale status
tailscale ip -4    # returns the 100.x.y.z tailnet IP
```

Reach the service at `https://<tailnet-ip>:<port>` (or MagicDNS name `https://<hostname>:<port>` if enabled), from any device on the tailnet.

## Serving local ports over the tailnet (`tailscale serve`)

To expose a loopback-only service (e.g. Hermes API at 127.0.0.1:8644, a local dashboard) to the tailnet without giving it a public port:

```bash
# HTTP mode — no TLS, but tailscale wraps the tunnel
sudo tailscale serve --http=8645 127.0.0.1:8644

# HTTPS mode — tailscale-issued cert for the tailnet DNS name
sudo tailscale serve --https=8445 127.0.0.1:8644
```

**How it works** — tailscale serve binds the given port on the 100.x tailnet IP AND the MagicDNS name. Traffic arrives inside the tailnet only (no public internet). The serve proxy does NOT rewrite the Host header — the upstream receives the original client Host (see upstream constraints below).

**Verification** — from another tailnet device or from the gateway host by 100.x IP:
```bash
curl -s -m 8 http://100.100.64.x:8645/health
```

**Listing active serve routes:**
```bash
tailscale serve status
```

**Removing a serve route:**
```bash
sudo tailscale serve --https=8445 off
sudo tailscale serve --http=8645 off
```

**Pitfall — upstream Host-header validation.** Some applications (Hermes gateway, some web frameworks) validate the incoming Host header against a whitelist. `tailscale serve` passes the client's Host header unchanged — a request arriving at the tailnet IP has `Host: 100.100.64.x` which the upstream may reject (404). Workarounds in order of preference:
1. **Use the tailnet DNS name** — `http://hostname:8645` (MagicDNS resolves to the 100.x IP, but Host header carries the accepted name). This is the cleanest path.
2. **Trick the client Host** — set the Host header explicitly (`curl -H 'Host: hostname' http://100.100.64.x:8645/`). Works from curl but SDKs cannot set Host.
3. **Bridging proxy** (last resort) — run tiny caddy/nginx on the tailnet that rewrites Host before forwarding.

**Pitfall — `tailscale serve` binds the tailnet IP only, NOT 0.0.0.0.** The port is NOT reachable from LAN IPs or localhost; only from tailnet interfaces. For LAN access, bind differently (e.g. nginx on LAN IP; tailscale for remote).

**Reference:** `references/tailscale-serve-patterns.md` — common patterns, flags reference, and hermes API specifics.

### Ad-hoc static file serving (no sudo, no tailscale serve)

For quick one-off sharing of static files (HTML reports, data exports, memory dumps) without configuring the `tailscale serve` proxy:

```bash
# Start Python HTTP server in the target directory
python3 -m http.server <port> --bind 0.0.0.0 --directory /path/to/dir

# Get this machine's Tailscale IP
tailscale ip -4

# Access from any tailnet device at:
# http://100.100.x.y:<port>/filename
```

**Caveats:**
- Binds `0.0.0.0:<port>` — reachable from both LAN and tailnet. If the service should be tailnet-only, prefer `tailscale serve`.
- No TLS. Tailscale's tunnel encrypts the transport, but the HTTP itself is plaintext between tunnel endpoints. Fine for internal reporting; not suitable for credentials.
- No authentication. Anyone on the LAN or tailnet can read the files. Stop the server when done sharing.

**Choosing between approaches:**

| Need | Tool |
|---|---|
| I need a file served *right now* | `python3 -m http.server` + `tailscale ip -4` |
| I need a persistent tailnet-only endpoint | `tailscale serve --http` or `--https` |
| I need TLS + tailnet-only | `tailscale serve --https` |
| I need to proxy an existing local service | `tailscale serve <local-addr>` |

## Liam's tailnet state (2026-09-29)

- Tailnet: `tail36fb9.ts.net`, owner only liamdecareaux2001@gmail.com, 6 nodes: hermes 100.100.64.121 (LXC), iphone-15-plus-1 100.106.243.70 (hostname literally "localhost"), Kelper 100.71.65.102, P-5960-3999 100.91.180.4 (Windows), tailscale 100.67.121.61 (TrueNAS app), tycho 100.77.181.106.
- **Subnet routing: the TrueNAS Tailscale app (node `tailscale`) is the subnet router for LAN 10.2.1.0/24** (also advertises 192.168.1.0/24, 0.0.0.0/0, ::/0 — redeploy carried these). tycho has `--accept-routes` set. Ping 10.2.1.177 from tycho verified working 2026-09-29.
- **Broken-LAN-ping triage chain (in order):** node must advertise route → route approved in control plane → client needs `--accept-routes` → target must route replies back. Check via Admin API `GET /device/{id}/routes` (advertisedRoutes vs enabledRoutes) before touching anything else. Fresh TrueNAS app deploys join with default settings — NO routes advertised; the subnet-router config must be set in the app form (Advertise routes field) and app re-deployed.
- ACL is effectively open: wildcard grant `src * → dst *`. Stale cruft in ACL file (deleted-node hosts `tailscale-test`/`framework`/`nas`, `group:example`/`group:dev` with nonexistent bob@example.com) — never tightened yet.
- Admin API key lives at `/home/liam/.config/tailscale/api-key` (chmod 600, `curl -u "$(cat /home/liam/.config/tailscale/api-key):"`). Scope all+all:read, expires 2026-12-28, user pasted it in chat once — regen-and-swap suggested. Audit snapshots in orchestrator scratch `ts-audit/`.

## Security

- Never expose browser-desktop / webtop ports (3001, 6901, etc.) to the public internet. Tailscale IS the isolation.
- Do NOT recommend a Cloudflare Tunnel or port-forward for containers with GUI-level filesystem access (webtop provides passwordless sudo + vault access).
- VNC/basic-auth passwords: rotating requires a container restart — if there's a standing "never restart this container" rule, flag the risk and ask, don't act.

## Verification checklist after any Tailscale change

1. `tailscale status` shows the node Up + tailnet IP
2. `curl -sk -o /dev/null -w "%{http_code}" https://127.0.0.1:<port>/` on the host confirms the app still serves (401 = auth login screen, which is healthy)
3. Service reachable from a tailnet device at `https://<tailnet-ip>:<port>`

## References

- `references/obsidian-webtop-deployment.md` — Liam's deployed obsidian-webtop specifics (ports, mount, login, never-restart rule).
- `references/tailscale-dns-configuration.md` — MagicDNS, global nameservers, Override toggle interaction. How resolv.conf gets built, per-machine opt-out, verification commands.