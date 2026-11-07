# Tailscale DNS Configuration

How MagicDNS, global nameservers, the Override toggle, and local DNS interact.

## Architecture

```
app query → 100.100.100.100 (MagicDNS stub resolver)
              ├── tailnet names → resolved locally by tailscaled
              └── everything else → forwarded to Global nameservers (in order)
```

**`100.100.100.100`** is NOT a DNS server — it's a stub resolver running in `tailscaled`. It answers tailnet names itself and proxies everything else upstream.

## Admin Console: DNS page controls

| Control | Where | Effect |
|---------|-------|--------|
| **MagicDNS toggle** | DNS page, top | When ON, every client gets `nameserver 100.100.100.100` in resolv.conf + `search <tailnet>.ts.net`. When OFF, clients use whatever the global nameservers list says directly (no 100.x resolver). |
| **Global nameservers** | DNS page, list | Upstream resolvers that `100.100.100.100` (or clients, if MagicDNS is off) forward to. Order matters: first server is tried first, subsequent ones are fallbacks on failure/timeout. Supports public DNS (9.9.9.9, 1.1.1.1), internal DNS servers (192.168.1.90, 10.2.1.x), or Custom entries. |
| **Override DNS servers** toggle | DNS page, between Global and Local sections | When ON (default): tailscaled overwrites `/etc/resolv.conf` with ONLY MagicDNS servers (`100.100.100.100`, `fd7a:115c:a1e0::53`). The client's DHCP/local DNS is wiped. When OFF: tailscaled adds MagicDNS servers on TOP of the client's existing local DNS — resolv.conf shows both MagicDNS and local DHCP DNS (e.g. router @ 192.168.1.90). |
| **Local DNS settings** | DNS page, section below override | Read-only display of what each node's DHCP/local DNS is. Only informational; you change behavior via Override + Global nameservers. |

## What resolv.conf looks like

**Override ON (default):**
```
nameserver 100.100.100.100
nameserver fd7a:115c:a1e0::53
search tail36fb9.ts.net
```
Clients talk ONLY to MagicDNS. Tailscaled forwards to global nameservers.

**Override OFF:**
```
nameserver 100.100.100.100
nameserver fd7a:115c:a1e0::53
nameserver 192.168.1.90       ← client's DHCP DNS preserved
search tail36fb9.ts.net
```
Clients can query MagicDNS (for tailnet names) OR the local DNS (for LAN hostnames) independently. Each is tried in order by the OS stub resolver.

## Common scenarios

### I want 100.100.100.100 AND my router's DNS (192.168.1.90) both in resolv.conf

Untick **Override DNS servers** in the admin console DNS page. This is a tailnet-wide setting. After the change, restart tailscaled on the client:
```bash
sudo systemctl restart tailscaled
cat /etc/resolv.conf   # verify both nameservers present
```

### I want MagicDNS but my local DNS should NOT be visible to other tailnet nodes

Override ON is fine — tailscaled handles all resolution. You don't need local DNS in resolv.conf; the MagicDNS stub forwards to your global nameservers, including your internal DNS if you add it to the Global list.

### I want MagicDNS only on some machines, local DNS only on others

Per-machine opt-out:
```bash
sudo tailscale set --accept-dns=false   # removes MagicDNS, returns to local DHCP DNS
```
This removes 100.100.100.100 from THAT machine only. That node loses MagicDNS — tailnet names must be reached by 100.x IP or fully qualified.

## Verification

```bash
# What resolvers does this machine have?
cat /etc/resolv.conf

# What is Tailscale doing?
tailscale dns status

# Can I resolve a tailnet name?
resolvectl query unifi.tail36fb9.ts.net
# Or: drill unifi.tail36fb9.ts.net

# Can I resolve a local LAN name?
resolvectl query some-lan-hostname

# What upstream nameservers is MagicDNS forwarding to?
# Check debug prefs for CorpDNS
cat /var/lib/tailscale/tailscrolled.state 2>/dev/null || sudo tailscale debug prefs | grep -i dns
```

## Pitfalls

- **Editing `/etc/resolv.conf` by hand is futile.** Tailscaled overwrites it on restart and at intervals. Change behavior via the admin console or `tailscale set --accept-dns`.
- **Override is tailnet-wide**, not per-machine. If one node needs local DNS preserved, set `--accept-dns=false` on that specific machine.
- **The Global nameservers list order matters** only as failover priority, not as resolv.conf entry order. Tailscale does NOT render each global nameserver as a separate `nameserver` line in resolv.conf — clients see only `100.100.100.100` (or local DNS + 100.x when Override is off). The forwarding order is managed inside tailscaled.
- **`--accept-dns=false` is an ALL-or-nothing per-machine off-switch.** It removes MagicDNS entirely; you cannot use it to selectively add 192.168.1.90 while keeping MagicDNS. That's what the Override toggle does.

## Reference: Tailscale docs

- https://tailscale.com/kb/1054/dns — official DNS overview
- https://tailscale.com/kb/1268/dns-directory — Domain Directory (split DNS per domain)
