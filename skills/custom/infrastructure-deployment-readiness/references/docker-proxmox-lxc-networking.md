# Docker Networking on Proxmox LXC Containers

## When This Reference Applies

A Docker container is running, healthy, and has a port mapped to `0.0.0.0` — but external machines on the same subnet get `ERR_CONNECTION_REFUSED`.

## Typical Presentation

```bash
# From inside the container — looks perfect
docker ps
# CONTAINER ID   STATUS (healthy)   PORTS
# 0.0.0.0:8787->8787/tcp

curl -s http://127.0.0.1:8787/health    # 200 OK
curl -s http://10.2.1.136:8787/health    # 200 OK

# From another machine on the same subnet
# → ERR_CONNECTION_REFUSED
```

## Root Cause

The host is an **LXC container** running on Proxmox. Three factors combine:

1. **No iptables inside the container** — Proxmox LXC containers typically don't have `iptables` installed. Docker's port-forwarding relies on iptables NAT rules (`DNAT`) to redirect host traffic to the container bridge. Without iptables, Docker falls back exclusively to `docker-proxy` (userland proxy), which listens on `0.0.0.0:<port>` and forwards to the container's bridge IP.

2. **docker-proxy works from inside the host** — Because the proxy binds `0.0.0.0`, it's reachable from the container's own network stack. `curl http://<container-ip>:8787` works from inside because the LXC container sees its own IP stack directly.

3. **Proxmox host firewall** — The Proxmox host applies firewall rules at the **container level**, before traffic reaches the LXC's network stack. Even though docker-proxy is listening on `0.0.0.0:8787` inside the container, the Proxmox host drops/rejects inbound traffic to that port before it reaches the container.

## Diagnostic Workflow

```bash
# 1. Is this an LXC container?
systemd-detect-virt
# → "lxc" means yes

# 2. Is iptables available?
which iptables
# → empty = not installed (expected on LXC)

# 3. Is docker-proxy running for the port?
ps aux | grep docker-proxy | grep <port>

# 4. Does the service respond from inside?
curl -s http://127.0.0.1:<port>/health
curl -s http://<container-ip>:<port>/health

# 5. Test from the Proxmox host (run on hypervisor, not inside LXC):
ssh proxmox-host "nc -zv <container-ip> <port>"
# → succeeds from host but fails from external = Proxmox host firewall blocking
```

## Fix

Add a firewall rule on the **Proxmox host** for the container.

**Via Proxmox web UI:** Container → Firewall → Rules → Add → Direction=In, Action=Accept, Protocol=TCP, Dest. Port=<port>

**Via Proxmox host CLI:**
```bash
pvectl firewall add <CT_ID> --action ACCEPT --proto tcp --dport <port>
```

## Docker-on-LXC Constraints

- **No bridge network isolation** — Docker's default bridge can't isolate containers without iptables
- **`docker run -p` via userland proxy only** — Fine for web UIs/APIs; for high-throughput, use `--network host` or macvlan
- **macvlan works** — Attaches container directly to LAN, bypasses docker-proxy
- **`--network host` works** — Binds directly to LXC network stack, loses port mapping flexibility

## Comparison: Proxmox VM vs LXC for Docker

| Factor | LXC Container | Proxmox VM |
|--------|---------------|------------|
| iptables | Usually absent | Full kernel support |
| docker-proxy | Only option | Fallback (iptables preferred) |
| Proxmox firewall | Applied per-container | Applied per-VM |
| Performance | Near-native | ~2-5% overhead |
| Port reachability | Blocked by host firewall by default | Depends on VM firewall |

## Key Commands

```bash
systemd-detect-virt              # "lxc"
which iptables                   # empty on LXC
docker port <container>          # Show host mappings
ps aux | grep docker-proxy       # Userland proxy processes
```