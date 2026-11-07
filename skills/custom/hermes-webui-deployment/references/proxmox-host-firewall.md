# Proxmox Host Firewall — External Access Troubleshooting

## When to Use This

A Docker container in a Proxmox LXC is healthy and responding locally, but external machines get **`ERR_CONNECTION_REFUSED`** (TCP RST, not timeout).

## Diagnostic Signs

- `curl http://localhost:8787` and `curl http://<container-ip>:8787` both work **from inside the container**
- `curl http://<host-ip>:8787` works when run **from inside the LXC** but fails from other machines
- `ss -tlnp` on the LXC shows the port listening on `0.0.0.0:<port>` with docker-proxy running
- `iptables -L` returns nothing — **iptables is not installed** inside the LXC (the giveaway)
- No firewall services (firewalld, ufw, nftables) are running inside the container
- No iptables/nftables rules are configured inside the LXC

## Root Cause

The **Proxmox host** (hypervisor) has a firewall that blocks inbound traffic to the container on that port. This firewall is invisible from inside the LXC — it operates at the `pve-firewall` level on the host.

## How to Confirm (from Proxmox host)

```bash
# Check if the container has firewall rules
pve-firewall status
cat /etc/pve/firewall/<CTID>.fw   # e.g., /etc/pve/firewall/100.fw
```

## Fix

### Option A: Proxmox Web UI

1. Navigate to your container in the Proxmox UI
2. Go to **Firewall** tab
3. Add a rule:
   - **Direction:** In
   - **Action:** ACCEPT
   - **Protocol:** TCP
   - **Dest. Port:** `<port>` (e.g., 8787)
   - **Source:** (your LAN subnet, e.g., `10.2.1.0/24`, or leave as any)

### Option B: Proxmox Host CLI

```bash
# Add a rule allowing the port
pve-firewall allow-destination <port> -ct <CTID>

# Or use iptables directly on the host
iptables -I PVEFW-IN 1 -p tcp --dport <port> -j ACCEPT
```

## Related Patterns

| Symptom | Likely Cause |
|---------|-------------|
| Connection refused (TCP RST) immediately | Proxmox host firewall blocking the port |
| Connection timeout (no response) | Network routing issue, VLAN ACL, or LXC not on that subnet |
| Works on localhost only, not on host IP | Docker port not bound to `0.0.0.0`, or docker-proxy not running |
| Works from inside LXC but not from host | LXC on isolated bridge, no routed access |

## Verify the Fix

After adding the firewall rule on the Proxmox host, test from another machine:

```bash
curl -s -o /dev/null -w "%{http_code}" http://<lxc-ip>:<port>
# Expected: 200 (or redirect 302/301 depending on service)
```