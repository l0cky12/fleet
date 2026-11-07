---
name: tailscale-security-audit
title: Tailscale Tailnet Security Audit
description: "Use for read-only tailnet audit: evidence, findings, fixes."
version: 1.0.0
author: hermes-orchestrator
license: MIT
metadata:
  hermes:
    tags: [devops, tailscale, security, audit]
    related_skills: [tailscale-remote-access]
---

# Tailscale Tailnet Security Audit

## When to Use

Use when the user asks for a tailnet security review, audit, or posture check — or reports a concern about Tailscale config. Also use when deploying or modifying subnet routes, exit nodes, or ACL changes to establish the before-state baseline.

## Core Pitfalls

### zsh does not word-split variables

When giving the user pasteable commands for a zsh shell, write the FULL command each time — do NOT use variable substitution (`TS="docker exec ..."` then `$TS tailscale status` fails in zsh because zsh doesn't word-split on spaces the way bash does). Plain repeated commands:
```bash
sudo docker exec ix-tailscale-tailscale-1 tailscale status --json
```
NOT:
```bash
TS="sudo docker exec ix-tailscale-tailscale-1"
$TS tailscale status --json   # fails
```

### TrueNAS SCALE 24.10+ uses Docker, not k3s

TrueNAS SCALE 24.10 (Electric Eel) replaced k3s with Docker Compose for apps. If the user says TrueNAS 25.10, skip k3s entirely and use:
```bash
sudo docker ps | grep -i tail
```
Then exec:
```bash
sudo docker exec ix-tailscale-tailscale-1 tailscale status --json
```
The container name pattern is `ix-<app-name>-tailscale-1`.

### Remote host unreachable — provide pasteable blocks

When the orchestrator cannot SSH to the target host (no key, wrong auth, host unreachable from Hermes container), stop guessing IP/port combos and provide the user with copy-pasteable command blocks. Structure them as:
1. One block for pod/container discovery
2. One block for all read-only collection
3. One block for admin console items
Label each with what output is expected and ask the user to paste raw results.

## Phase 1 — Node Evidence Collection

Collect from every tailscale node (or at minimum, subnet-router nodes). All commands are read-only.

### 1. Identify the tailscale container/process

```bash
# Docker-based (TrueNAS 24.10+):
sudo docker ps | grep -i tail

# k3s-based (TrueNAS <24.10):
sudo k3s kubectl get pods -A | grep -i tail

# Host-level install:
tailscale version
```

### 2. Collect evidence (one block)

For Docker:
```bash
CONTAINER_NAME=ix-tailscale-tailscale-1
sudo docker exec $CONTAINER_NAME tailscale version
sudo docker exec $CONTAINER_NAME tailscale status --json
sudo docker exec $CONTAINER_NAME tailscale debug prefs
sudo docker exec $CONTAINER_NAME tailscale dns status
sudo docker exec $CONTAINER_NAME sh -c 'ls -la /var/lib/tailscale/'
```

For host-level install:
```bash
tailscale version
tailscale status --json
tailscale debug prefs
tailscale dns status
sudo ls -la /var/lib/tailscale/
```

### 3. Verify current stable version

Search the web for the latest Tailscale stable version to compare against the node version. One patch behind is Low; more than one minor version behind is Medium.

## Phase 2 — Admin Console Review

Request the user paste (or review together via screenshare):

1. **ACL policy JSON** from https://login.tailscale.com/admin/acls — determines whether findings like "open exit node" are contained or severe
2. **Machines list** from https://login.tailscale.com/admin/machines — confirm key-expiry status on each node, exit-node approval, spot stale/decommissioned devices
3. **Tailnet lock** status at https://login.tailscale.com/admin/settings/lock
4. **DNS / HTTPS cert** settings

## Analysis Checklist

For each finding, rank HIGH / MEDIUM / LOW and attach evidence.

### HIGH

| Check | What to look for | Evidence source |
|-------|------------------|-----------------|
| Tailnet lock disabled | `debug prefs` → `NetworkLockKey` all zeros, or admin/settings/lock shows "not enabled" | debug prefs, admin console |
| Key expiry disabled on a node | `status --json` → node block has NO `KeyExpiry` field (peers always have it; its absence on Self means disabled) | status --json, admin Machines page toggle |
| Pre-auth keys found in state dir | Unattended auth keys in `/var/lib/tailscale/` or env vars | state dir listing |

### MEDIUM

| Check | What to look for | Evidence source |
|-------|------------------|-----------------|
| Exit node advertised + approved | AdvertiseRoutes has `0.0.0.0/0` and `::/0`; `ExitNodeOption: true` | debug prefs, status --json PrimaryRoutes |
| Subnet router with NoStatefulFiltering=true | `debug prefs` → `NoStatefulFiltering: true` while subnet routes are active | debug prefs |
| Router accepts routes from peers | `debug prefs` → `RouteAll: true` (accept-routes) — can silently change routing if another device advertises | debug prefs |
| ShieldsUp false on sensitive node | `debug prefs` → `ShieldsUp: false` (inbound connections allowed through ACL); true = drop all inbound | debug prefs |
| Overly broad ACL (wildcard `*`) | ACL JSON from admin console | Phase 2 |
| Stale/decommissioned nodes still in tailnet | `status --json` → peers with `Online: false` for extended period + `LastSeen` far in past | status --json, admin Machines |
| ACL contains deleted-user references or stale groups | Admin ACL JSON references users/groups that no longer exist | Phase 2 |

### LOW

| Check | What to look for | Evidence source |
|-------|------------------|-----------------|
| Version behind stable | Compare against web-search result for latest stable | tailscale version, web search |
| Tailscale DNS disabled (CorpDNS=false) | `debug prefs` → `CorpDNS: false` while MagicDNS is enabled tailnet-wide | debug prefs, dns status |
| Taildrop/file-sharing enabled on all nodes | Status/cap shows file-sharing capability | status --json CapMap |
| HTTPS cert capability enabled | `CertDomains` populated in status | status --json |

### GOOD (note as verified)

- All peer keys have expiry dates set (peers show `KeyExpiry` with future date)
- No auth keys/pre-auth keys in /var/lib/tailscale/
- tailscaled.state is `0600 root` or equivalent
- Tailscale SSH off (`RunSSH: false`)
- Backend `Running` and container/process healthy
- Netfilter mode active (mode 2 = on)
- No tags on nodes (consistent with single-user personal tailnet)

## Finding Severity Template

Write findings as:

**N. Title** — [HIGH|MEDIUM|LOW]
- **Evidence:** Specific field/value from collected data
- **Why it matters:** Mechanism of the risk in language specific to THIS topology
- **Fix:** Concrete command or admin console action

## Remediation Priority Order

1. Tailnet lock (enables node signing)
2. Key expiry on all nodes (limit credential lifetime)
3. Exit node scope (drop if unused, ACL-restrict if needed)
4. NoStatefulFiltering enable (stateful filtering for subnet routes)
5. --accept-routes=false on non-routing nodes
6. Version update
7. ACL cleanup (remove stale groups/users, narrow wildcards)
8. Remove stale/unused nodes
