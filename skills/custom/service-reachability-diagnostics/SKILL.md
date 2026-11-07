---
name: service-reachability-diagnostics
description: "Use when a Docker-published port fails externally."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos]
metadata:
  hermes:
    tags: [networking, docker, lxc, proxmox, firewall, ufw, pve-firewall, troubleshooting, reachability]
    related_skills: [reverse-proxy-diagnostics, systematic-debugging, linux-ssh-remote-diagnostics]
---

# Service Reachability Diagnostics

## When to Use

Use when a web service published via Docker (`-p 0.0.0.0:PORT->target`) on a remote Linux host is **unreachable from an external client** — direct `http://HOST:PORT` times out or refuses, even though `docker ps` shows it bound to `0.0.0.0`. Distinguish from `reverse-proxy-diagnostics`: this skill is for when **direct IP:port access also fails** (no domain/proxy involved, or the proxy isn't the question).

Symptom markers:
- `docker ps` shows `0.0.0.0:8081->8080/tcp` but `http://HOST:8081` times out / HTTP 000.
- SSH to the host works, but the published app ports don't.
- Recurring pattern: service is "up" inside but silently unreachable from outside.

## Core Method: Layer-isolate with a control port

Never guess. Prove which layer drops the packets by testing the **same service at increasing distance**, plus one **known-open control port** (usually SSH :22) to distinguish "network path is down" from "this specific port is blocked."

1. **In-container localhost**: probe the published port on the host itself.
```bash
ssh -i /home/liam/.ssh/id_ed25519_home root@HOST \
  'curl -sI -m 5 http://127.0.0.1:8081/'      # fails if curl absent -> use wget
```
Note: `curl` is frequently NOT installed on minimal Debian LXC/Docker hosts. Fall back to `wget -S --timeout=5 -O /dev/null http://127.0.0.1:8081/` or `python3 -c "import urllib.request;print(urllib.request.urlopen('http://127.0.0.1:8081/').status)"`.

2. **Own interface IP**: probe `http://HOST_IP:PORT` **from inside the host**. Serving here + on localhost proves the app and listener are healthy and UFW/iptables in this netns allow the port.

3. **External (from the client's machine)**: probe `http://HOST_IP:PORT`. Also capture a control port:
```bash
timeout 6 bash -c 'echo > /dev/tcp/HOST/22'    && echo "TCP22 OPEN"
timeout 6 bash -c 'echo > /dev/tcp/HOST/8081'  && echo "TCP8081 OPEN" || echo "TCP8081 CLOSED/timeout"
```

**Connection refused ≠ dead host.** If a port shows `Connection refused` from one source but an external multi-region TCP probe confirms it's open, the block is IP-specific — typical of fail2ban REJECT (icmp-port-unreachable → `Connection refused` on Linux), source ACL, or ufw deny-from. Use check-host.net to distinguish:
```bash
curl -s --max-time 30 -H "Accept: application/json" "https://check-host.net/check-tcp?host=HOST:PORT&max_nodes=3"
# returns a request_id; poll https://check-host.net/check-result/<REQ> after 10s
# All nodes connecting + your client refused = IP-specific block, not server-down
```

**Interpretation matrix** (the whole diagnosis is this table):
| localhost | own-IP (inside) | external | reading |
|-----------|-----------------|----------|---------|
| 200 | 200 | 200 | Fully reachable — problem is client-side DNS/proxy/cache, not the host |
| 200 | 200 | timeout (22 open) | App fine, guest firewall fine → **blocked upstream of / outside the guest** (Proxmox pve-firewall, or a router/VLAN ACL). See LXC section. |
| timeout | timeout | timeout | Guest firewall (UFW default-deny) or listener not on 0.0.0.0 |
| connection refused locally | — | — | App broken / not listening / wrong port mapping |

**Distinguish "blanket pve-firewall drop" from "source/cross-VLAN ACL drop" — add a same-subnet vantage test (critical).** The external-timeout row above is ambiguous: a *blanket* node pve-firewall drop (e.g. `IN DROP ... --dport 8081,8082` with no allow) would break the port for **everyone**, same-subnet and cross-VLAN alike. If you can probe the target from any device on the **same L2 subnet** as the guest (e.g. another `10.2.1.x` host), do it:
```bash
# from a same-subnet host (NOT the failing client's VLAN):
timeout 5 bash -c 'echo >/dev/tcp/10.2.1.138/8081' && echo SAME-SUBNET OPEN || echo SAME-SUBNET timeout
timeout 5 curl -s -o /dev/null -w "%{http_code}\n" http://10.2.1.138:8081/
```
- **Same-subnet OPEN + external (cross-VLAN) timeout** ⇒ the drop is **source/cross-VLAN specific**, NOT a blanket node drop. It's either a *source-restricted* pve-firewall allow rule (default-deny otherwise, so non-matching VLANs are dropped on the high ports while `22` is allowed from anywhere) **or an upstream inter-VLAN ACL on the L3 router/gateway**. The fix point differs accordingly and you cannot assume it's the node.
- **Same-subnet ALSO timeout** ⇒ consistent with a genuine blanket node pve-firewall drop; fix belongs on the node.

When cross-VLAN-only, you must determine which enforcer is responsible before proposing the fix — that needs node/router access (see below). Merely asserting "add an allow rule on the node" is wrong if the drop is an upstream router ACL.

## The LXC/Proxmox trap (critical)

If the "host" is an **LXC container** under Proxmox (check: `/proc/1/cgroup` shows `init.scope`/`user.slice`, there is **no `/etc/pve/`** inside — that filesystem belongs to the Proxmox node and is NOT mounted in the guest), then:

- The guest holds its own routable bridge IP (e.g. `eth0 = 10.2.1.138/24`, a veth `eth0@if38 link-netnsid 0`). It is typically **bridged, not NAT'd**.
- ALL inbound traffic to that IP traverses the **Proxmox node's pve-firewall first** (config at `/etc/pve/firewall/cluster.fw`, host `.fw`, and per-CT rules). You **cannot see or change it from inside the guest**.
- A permissive in-guest UFW (`ufw status`: `8081/tcp ALLOW`) + healthy localhost/own-IP responses + external timeout **while SSH :22 is open** is the signature of the **host-side pve-firewall dropping the high ports but permitting 22**. Port 22 works because SSH is typically allowed through pve-firewall; high HTTP ports are not.
- **Action**: the fix is on the Proxmox **node** (add pve-firewall allow rules for 8081/8082, or edit `/etc/pve/firewall/...`), NOT in the container. Say so explicitly — don't waste effort tightening the guest's UFW.

## Confirm host facts read-only

```bash
ssh -i /home/liam/.ssh/id_ed25519_home root@HOST '
  ss -tlnp | grep -E "8081|8082"          # docker-proxy listening on 0.0.0.0:PORT?
  ufw status verbose                      # default deny incoming? ports ALLOWed?
  iptables -L -n -v | head -40            # INPUT policy / ufw chains / DOCKER DNAT
  iptables -t nat -L PREROUTING -n -v     # DOCKER DNAT to container IPs present?
  ip -4 addr show                         # confirm own IP + bridge interfaces
  cat /proc/1/cgroup                      # LXC? (init.scope) vs bare metal
  ls /etc/pve 2>&1                        # absent inside LXC -> real pve-fw is on the node
'
```
`docker ps --format "{{.Names}} {{.Ports}} {{.Networks}}"` for exact published mappings.

## Deliver the verdict, then the fix location

Give a crisp verdict from the matrix ("apps serve fine locally, no in-container firewall block — the issue is network reachability/firewall **on the Proxmox host**"), then state WHERE the fix lives. If the block is upstream/invisible, say you cannot reach the node's firewall config from the guest key and that node-level root is required.

This is a **read-only** diagnostic pattern: do not restart/redeploy containers or edit firewall rules while triaging. Keep the host in a no-change state until the root cause is proven.

## Pitfalls
- `curl` often missing on minimal LXC hosts — use `wget`/`python3` instead; don't stall on it.
- SSH key used by the orchestrator may live at `/home/liam/.ssh/id_ed25519_home` but the SSH error may claim the resolved path is under the Hermes profile home (`~/.hermes/profiles/.../home/.ssh/`) which doesn't exist. Use the **absolute path** `/home/liam/.ssh/id_ed25519_home`.
- Reaching your own IP from inside the host still traverses the guest's INPUT chain, so its success only proves the *guest* firewall — it does NOT prove external reachability.
- `nc`/`timeout bash /dev/tcp` "closed vs timeout" (syn-ignored vs rejected) can hint at DROP vs REJECT (drop = firewall, reject = closed port), but with UFW/Docker both may surface as timeout; rely on the matrix + control port, not the exact error.

## Reference
See `references/lxc-pve-firewall-case-2026-08.md` for a full worked example (Docker finance-dashboard :8081 + calorie-tracker :8082 on an LXC at 10.2.1.138).
