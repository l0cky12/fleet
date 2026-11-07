---
name: reverse-proxy-diagnostics
description: "Use when domain fails but direct IP:port works."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos]
metadata:
  hermes:
    tags: [reverse-proxy, nginx-proxy-manager, dns, troubleshooting, networking, caddy, npm]
    related_skills: [systematic-debugging, web-research, local-knowledge-base]
---

# Reverse Proxy Diagnostics

## When to Use

Use when a service behind a reverse proxy (Nginx Proxy Manager, Caddy, nginx, etc.) is inaccessible via its domain name, but direct IP:port access works:

- `https://papercut.nomma.tech` → "can't find the server" / timeout / error, but `https://10.1.0.113:9192` works
- A proxied app returns errors, timeouts, or connection refused through the domain
- Clients see "server not found" or "DNS_PROBE_FINISHED_NXDOMAIN"
- Internal vs external access inconsistency

## Core Principle: DNS Is Always the First Check

Before investigating NPM config, firewall rules, or application settings — **verify DNS resolution first**. A missing or wrong DNS record is the #1 cause of "can't reach domain" errors, and it's the cheapest thing to diagnose.

## The Diagnostic Layers

Troubleshoot in this order, stopping when you find the broken layer:

### Layer 1: DNS Resolution Chain

Check DNS at every level where the domain might be configured:

**1. Authoritative DNS (public)**
```bash
# Find the authoritative nameservers for the domain
dig nomma.tech NS +short

# Query the authoritative NS directly for the specific record
dig papercut.nomma.tech @craig.ns.cloudflare.com +short
```

**2. Internal DNS (if applicable)**
```bash
# Check the system's configured DNS
cat /etc/resolv.conf

# Query the internal DNS server directly
nslookup papercut.nomma.tech 10.2.1.1
dig papercut.nomma.tech @10.2.1.1 +short
```

**3. Public fallback DNS**
```bash
dig papercut.nomma.tech @1.1.1.1 +short
dig papercut.nomma.tech @8.8.8.8 +short
```

**4. ANY query to authoritative NS** (to check if the record exists at all)
```bash
dig any papercut.nomma.tech @craig.ns.cloudflare.com +short
# Cloudflare returns "RFC8482" for ANY queries — this is expected, not a sign of missing records
```

**Interpret DNS results:**
| Result | Meaning |
|--------|---------|
| No answer from authoritative NS | Record does not exist in the DNS zone — you need to add it |
| No answer from internal DNS but exists at authoritative | Internal DNS doesn't have the record — add an internal A record or enable zone forwarding |
| No answer from public fallback but exists at authoritative | Public DNS isn't propagating yet — check TTL |
| Returns IP but it's wrong | DNS exists but points to wrong IP — update the record |

### Layer 2: Network Topology (from Documentation)

Map the environment before probing network connectivity. The user's vault likely contains the topology:

```bash
# Search the Obsidian vault for network/IP info
grep -r "10\.1\.0\." /home/liam/My\ Vault/ --include="*.md" | grep -v node_modules | head -20

# Look for network design docs
find /home/liam/My\ Vault/ -name "*network*" -o -name "*topology*" 2>/dev/null | head -10
```

**Key questions to answer:**
- What is the proxy server's IP? (e.g., NPM at 10.1.0.147)
- What is the backend service's IP? (e.g., PaperCut at 10.1.0.113)
- Are they on the same VLAN/subnet? (e.g., both in 10.1.0.0/22)
- What is the proxy's internal IP for internal clients? (e.g., 192.168.1.50)
- What DNS servers serve internal clients? (e.g., Windows DCs at 10.1.0.3, 10.1.0.144)

### Layer 3: Network Connectivity (from the Proxy Host)

**If you can SSH to the proxy host or its network**, verify connectivity:

```bash
# From the proxy host, check if it can reach the backend
nc -zv 10.1.0.113 9192

# Check if the backend service is listening
ssh user@10.1.0.113 "ss -tlnp | grep 9192"
```

**If you CANNOT reach the proxy/backend network** (common when investigating from a management/sandbox host on a different subnet):
- Document what you can't verify
- Recommend the user check from the proxy host directly
- The diagnosis is still useful — DNS failure is often the sole root cause

### Layer 4: Proxy Configuration (NPM-Specific)

**If you can access the NPM host**, check:

```bash
# Find the NPM container
docker ps --filter "name=npm" --filter "name=nginx-proxy"

# List proxy host configs
docker exec nginx-proxy-manager ls /data/nginx/proxy_host/

# Read a specific proxy host config
docker exec nginx-proxy-manager cat /data/nginx/proxy_host/$(docker exec nginx-proxy-manager ls /data/nginx/proxy_host/ | grep -i papercut).conf
```

**Check for known NPM pitfalls:**
- WebSocket headers disappearing after restart (add them via Advanced tab as a permanent workaround)
- `proxy_set_header Host $http_host` — needed to preserve the original Host header for CSRF validation
- HTTP vs HTTPS scheme mismatch between NPM and upstream
- SSL certificate not issued for the domain (NPM uses Let's Encrypt)

### Layer 5: Application-Specific Checks

For **PaperCut MF** specifically, check:
- **Port mapping:** 9192 (HTTPS admin API), 9191 (HTTP web UI), 9174 (Print Deploy HTTPS)
- **Host header enforcement:** Set `server.force-host-header=papercut.nomma.tech` in `server.properties`
- **CSRF protection:** `security.csrf-check.validate-request-origin=N` in `security.properties` (last resort only)
- **Print Deploy:** Uses port 9174 — this is a separate listener, not the web UI. If only 9191/9192 are proxied, Print Deploy won't work.

## Multi-Source Evidence Gathering

When diagnosing, gather evidence from multiple sources simultaneously:

```bash
# Batch: DNS chain check
for ns in $(dig nomma.tech NS +short 2>/dev/null); do
  echo "=== $ns ==="
  dig papercut.nomma.tech @$ns +short
done

# Batch: Public DNS check
for dns in 1.1.1.1 8.8.8.8 9.9.9.9; do
  echo "=== $dns ==="
  dig papercut.nomma.tech @$dns +short
done

# Internal DNS check
dig papercut.nomma.tech @$(grep nameserver /etc/resolv.conf | awk '{print $2}') +short
```

## Common Results Patterns

| Symptom | Most Likely Root Cause | Fix |
|---------|----------------------|-----|
| Browser: "can't find the server" / NXDOMAIN | DNS record doesn't exist | Add A record in DNS (Cloudflare or internal) |
| Browser: "connection refused" | Proxy not listening on that port, or firewall blocking | Check proxy container ports, firewall rules |
| Browser: "connection timed out" | Network path blocked between client and proxy | Check routing, firewall, VLAN ACLs |
| Browser: "SSL_ERROR_BAD_CERT_DOMAIN" | Proxy has wrong cert or no cert for this domain | Issue/update SSL cert in proxy |
| Browser: "ERR_CERT_AUTHORITY_INVALID" | Cert is valid for domain but CA not trusted by client | Internal/self-signed CA — extract root cert and install on client. See `references/internal-ca-trust.md` |
| Browser: "502 Bad Gateway" | Proxy can reach the domain but not the backend | Check backend connectivity from proxy host |
| Browser: "503 Service Unavailable" | Backend service is down | Check backend service status |
| PaperCut loads but actions fail | CSRF / Host header mismatch | Set `server.force-host-header` or `proxy_set_header Host $http_host` |
| PaperCut Print Deploy fails but web UI works | Port 9174 not proxied | Add proxy host or TCP stream for port 9174 |

## Investigation Checklist

- [ ] DNS record exists at authoritative NS? (Cloudflare, etc.)
- [ ] DNS record exists at internal DNS? (Windows DCs, Pi-hole, etc.)
- [ ] DNS record points to the correct IP (proxy, not backend)?
- [ ] Proxy server is reachable from the client's network?
- [ ] Proxy → backend connectivity works?
- [ ] Backend service is listening on the expected port?
- [ ] Proxy host is configured in NPM/Caddy for this domain?
- [ ] SSL certificate is issued and valid for this domain? (check issuer CN)
- [ ] Issuing CA is trusted by the client? (if not, see `references/internal-ca-trust.md`)
- [ ] Host header / CSRF settings are correct for the backend?
- [ ] Cross-VLAN firewall rules allow the traffic?