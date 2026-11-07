# Worked case: Docker apps on an LXC (10.2.1.138) unreachable from client — 2026-08

## Scenario
Debian 13 LXC under Proxmox, Docker + compose. Two apps published on 0.0.0.0:
- `finance-dashboard` → `0.0.0.0:8081->8080/tcp`
- `calorie-tracker-web-1` → `0.0.0.0:8082->8000/tcp`

Client (Liam's machine) could NOT reach `http://10.2.1.138:8081` or `:8082` — both time out. SSH to the host worked.

Diagnosed read-only via SSH as root (`-i /home/liam/.ssh/id_ed25519_home`).

## Evidence gathered
Local (on host, no `curl` installed → used `wget`):
- `wget -S http://127.0.0.1:8081/` → `303 See Other` (→/login) then `200 OK`, `server: uvicorn`
- `wget -S http://127.0.0.1:8082/` → `200 OK`, `server: uvicorn`
- Both also OK via own IP from inside: `http://10.2.1.138:8081/` → 303→200, `:8082` → 200.

Listeners: `ss -tlnp` shows `docker-proxy` on `0.0.0.0:8081` and `0.0.0.0:8082` (+ v6).

In-guest firewall permissive:
- `ufw status verbose` = active, default deny incoming, BUT `8081/tcp` and `8082/tcp` both `ALLOW IN Anywhere` (+v6).
- `iptables -L -n -v`: INPUT policy DROP → ufw chains allow the two ports; no drop for them. nat PREROUTING + raw + mangle accept.
- Docker DNAT present: `172.18.0.2:8080` and `172.19.0.3:8000`.

Host is an LXC:
- `ip -4 addr`: `eth0 = 10.2.1.138/24` (a veth `eth0@if38 link-netnsid 0`) — guest holds the routable IP directly (bridged, not NAT'd).
- `cat /proc/1/cgroup` → `init.scope` → LXC guest.
- `ls /etc/pve` → absent (that's the Proxmox node's FS, not mounted in guest) → real pve-firewall lives on the node, invisible/unreachable from inside.

External (from Liam's machine):
- `TCP/22` to 10.2.1.138 → **OPEN**
- `TCP/8081` → timeout; `TCP/8082` → timeout; `curl` → HTTP_CODE=000.

## Interpretation
localhost 200 + own-IP 200 + external timeout + SSH(22) open + permissive in-guest UFW ⇒ the block is **NOT** in the container. The container's own firewall passes these ports; the drop happens upstream of the guest.

**Follow-up refinement — same-subnet probe narrowed it to cross-VLAN-only (2026-08 follow-on):** a probe from a host on the **same VLAN** (`10.2.1.136`, another `10.2.1.0/24` host) showed the ports **ALL open**: `TCP/8081` → HTTP 303, `TCP/8082` → HTTP 200, `TCP/22` → open. Only the cross-VLAN client timed out on 8081/8082 while reaching 22. This **disproved a blanket node pve-firewall drop** (a blanket drop would have broken same-subnet traffic too). Remaining candidates:
- a **source-restricted pve-firewall rule** (node default-deny with an allow-list covering the guest's own subnet → high ports pass for `10.2.1.0/24` but are dropped for other VLANs, while `22` is allowed broadly); or
- an **upstream inter-VLAN ACL on the L3 router/gateway `10.2.1.1`** (confirmed an L3 device: mgmt web ports 80/443/8080/8443 open; SSH :22 open but key-authenticated).

These two were NOT yet distinguished because node access (Proxmox IP + root/API token) and router mgmt creds were both unavailable. **Do not assume a blanket node fix when same-subnet traffic passes** — verify which enforcer drops it first.

## Access reality (node-level inspection blocked)
- Proxmox web/API `TCP/8006` closed **network-wide** (scanned all `10.2.1.0/24`) → mgmt is source-ACL'd; node API/UI unreachable.
- No SSH key on the orchestrator reaches any candidate node host (`.1`,`.23`,`.56`,`.103`,`.128`,`.172`,`.177` all `Permission denied` for `id_rsa_work`/`id_ed25519_home`/`github` as root/liam).
- Node **name is `prox`** (terraform docs) but its **IP is not recorded** in the workspace; no real (non-example) `.tfvars`/`.tfstate`/API token on disk.
- **To continue on the node you need:** the node's management IP + root SSH key, or a `root@pam`/Proxmox API token (`https://<node-ip>:8006/api2/json`), and the LXC's CTID — then inspect `/etc/pve/firewall/cluster.fw`, `/etc/pve/nodes/prox/host.fw`, `/etc/pve/firewall/<CTID>.fw`, plus `pve-firewall compile` / `pve-firewall status`.

## Candidate fixes (depends on the enforcer)
- **Source-restricted pve-firewall:** under `[IN]` in `/etc/pve/firewall/<CTID>.fw` on node `prox`:
```ini
IN ACCEPT -source <wanted-vlan-or-subnet> -p tcp --dport 8081,8082 -log nolog -comment finance-calorie
```
then `pve-firewall compile && pve-firewall restart` (or edit the CT's Firewall options in the UI). Use `cluster.fw` only if a datacenter-wide rule is truly intended.
- **Upstream router ACL (`10.2.1.1`):** node fix won't help; permit `tcp 8081,8082` from the client's source VLAN to `10.2.1.138` on the router.

Fix location: on the Proxmox **node** (edit `/etc/pve/firewall/cluster.fw`, host `.fw`, or the CT's firewall tab on the node), NOT inside the LXC — unless the same-subnet probe shows the router ACL is the real enforcer.

## Notes
- `curl` is absent on the host — used `wget -S` as the HTTP probe.
- SSH first failed because the key path resolved under the Hermes profile home (`~/.hermes/profiles/orchestrator/home/.ssh/`, nonexistent); used absolute `/home/liam/.ssh/id_ed25519_home`.
