# PaperCut MF Behind Nginx Proxy Manager — Session Log

**Date:** 2026-07-25
**Domain:** `papercut.nomma.tech`
**Backend:** `https://10.1.0.113:9192`
**Proxy:** Nginx Proxy Manager (expected at 10.1.0.147)

## Symptom

`https://papercut.nomma.tech` → browser says "can't find the server."
`https://10.1.0.113:9192` → PaperCut web UI loads fine.

## Root Cause

**Missing DNS record.** `papercut.nomma.tech` had no DNS record at any level:
- Cloudflare (authoritative NS): no A/AAAA/CNAME record
- Internal DNS (10.2.1.1): no answer
- Public DNS (1.1.1.1, 8.8.8.8): no answer
- Even `npm.nomma.tech`, `it.nomma.tech`, `inv.nomma.tech` had no records

## Investigation Path Taken

### 1. DNS chain (did all of these)
```bash
dig papercut.nomma.tech @craig.ns.cloudflare.com +short    # authoritative
dig any papercut.nomma.tech @craig.ns.cloudflare.com +short # ANY check → "RFC8482"
nslookup papercut.nomma.tech 10.2.1.1                       # internal DNS
dig papercut.nomma.tech @1.1.1.1 +short                     # public fallback
```

### 2. Network topology mapping (from Obsidian vault)
Found network design doc at `My Vault/Archive/NOMMA Summer/NOMMA network desgin.md`:
```
PaperCut NG: 10.1.0.113
npm: 10.1.0.147
DC03: 10.1.0.3
DC2019: 10.1.0.144
Server/LAN: 10.1.0.0/22
```

### 3. Proxy host search
- NPM not running on the investigation host (10.2.1.136) or the `home` server (10.2.1.176)
- NPM is at 10.1.0.147 — on a different network segment, unreachable from the investigation host
- NPM container config, logs, and proxy host definitions could not be inspected

### 4. Prior documentation found
Existing diagnosis at `.hermes/kanban/attachments/t_52f03a0a/papercut-print-deploy-npm-diagnosis.md` (dated 2026-07-17) already identified the DNS gap for Print Deploy port 9174.

## Fix Needed

1. **Add DNS A record** for `papercut.nomma.tech`:
   - Cloudflare (public): point to NPM's public IP
   - Internal DNS (10.1.0.3, 10.1.0.144): point to NPM's internal IP (10.1.0.147 or 192.168.1.50)

2. **If Print Deploy also needs to work:** verify port 9174 is proxied in NPM and firewall allows NPM→PaperCut on TCP 9174.

## Lessons Learned

- DNS must be checked at the **authoritative nameserver level**, not just via the system resolver — system resolver may cache or forward differently.
- When the investigation host is on a different network segment than the proxy/backend, document **what you could confirm and what you couldn't**, so the user knows exactly which tests to run from the right network.
- The user's Obsidian vault is a rich source of network topology documentation — search it early.
- Prior diagnosis documents may exist in `.hermes/kanban/attachments/` from earlier sessions.