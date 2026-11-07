---
name: infrastructure-deployment-readiness
description: Deploy infra project—audit host, adapt distro, phased plan.
category: devops
triggers:
  - "Set up this [project] from my [distro] machine"
  - "Deploy [project] on [host]"
  - "Walk me through deploying [project]"
  - "What do I need on my host to run [project]"
  - "Show me what to prepare before deploying [project]"
---

# Infrastructure Deployment Readiness

Audit a target host against an existing infrastructure project's documented requirements, detect constraints, adapt for the target OS, and produce a phased deployment plan with user approval gates.

## Workflow

### Phase 0: Role Clarification

When the user says "set up a machine" / "I have a new [distro] box" / "configure this host," establish what the machine IS for before inferring anything. One focused question prevents wrong toolset, firewall posture, monitoring, and user-creation choices:

1. **What role will this host serve?** (general service LXC, dedicated agent workstation, database backend, network appliance, dev desktop)
2. **Is this a new provision or an existing host?** — LXC creation on PVE vs. configuring a running host
3. **Does an existing project deployment spec exist, or is this a blank baseline?**

Do not skip this step. The wrong role assumption costs more time than the question.

### Phase 1: Project Audit

Before touching the host, understand what the project requires:

1. **Read the project's key files** in parallel — README.md, docs/deployment.md, docs/resource-plan.md, docs/manual-steps.md, Makefile, .env.example
2. **Extract hard requirements**:
   - **Hardware**: RAM minimum, CPU cores, disk space
   - **Software**: KVM/libvirt, Terraform, Ansible, linters, CLI tools
   - **Files**: ISOs, cloud images, SSH keys, .env variables
   - **Networks**: subnets, DHCP scopes, static IPs
   - **VMs**: count, profiles, resource allocations, OS types
3. **Identify the build vs. deploy gap** — does the project need BUILDING from a spec, or is it ready to DEPLOY? (Build = use `infrastructure-project-from-spec`; Deploy = use this skill)
4. **Check for manual steps** — OPNsense install wizard, Windows OS installation, certificate enrollment. These require user interaction and should be flagged explicitly.

### Phase 2: Host Audit

Run a comprehensive host check. Batch all independent reads into one terminal call:

```bash
echo "=== CPU & KVM ==="
grep -cE '(vmx|svm)' /proc/cpuinfo && grep -cE '(vmx|svm)' /proc/cpuinfo || echo "0 vmx/svm"
ls -l /dev/kvm 2>/dev/null || echo "/dev/kvm MISSING"
echo ""
echo "=== libvirt ==="
systemctl is-active libvirtd 2>/dev/null || echo "libvirtd: not running/not found"
echo ""
echo "=== Required CLI tools ==="
for cmd in virt-host-validate virsh terraform ansible ansible-playbook ansible-lint yamllint shellcheck; do
  if command -v "$cmd" &>/dev/null; then echo "  [OK] $cmd"; else echo "  [MISS] $cmd"; fi
done
echo ""
echo "=== User groups ==="
groups
echo ""
echo "=== Memory & Disk ==="
free -g | grep Mem
df -h / | tail -1
echo ""
echo "=== OS check ==="
cat /etc/os-release 2>/dev/null | head -3 || uname -a
echo ""
echo "=== Kernel check ==="
uname -r
grep -q pve /proc/version 2>/dev/null && echo "KERNEL_TYPE=PVE" || echo "KERNEL_TYPE=standard"
```

### Proxmox LXC Host Audit

When the target is a Proxmox VE host (detect by checking `pveversion` or `/etc/pve/`), run a separate audit — the libvirt/KVM commands above don't apply. Batch all reads into one SSH call:

**PVE host discovery when the IP is unknown:**

When the Proxmox host IP is not given, scan the LAN's candidate IPs via SSH probing for `pveversion`. Batch all probes into one shell loop with short timeouts so every candidate is checked in one round:

```bash
for ip in <candidates>; do
    echo "== $ip"
    timeout 5 ssh -o BatchMode=yes -o ConnectTimeout=4 \
        -o StrictHostKeyChecking=accept-new \
        root@"$ip" "hostname; pveversion 2>/dev/null || echo not-pve" 2>&1
done
```

- Also try `liam@` when `root@` is denied (some PVE hosts restrict root SSH but allow sudoers via their user account).
- Check if port 8006 (Proxmox web UI) is reachable from your subnet as an additional discovery signal — but on this homelab, 8006 may be LAN-restricted even from adjacent containers on the same PVE host.
- If no PVE host responds, report which IPs are live (accept keys or prompt for password) vs. dead (no SSH reachable), and ask the user for the correct host.**

```bash
echo "=== PVE version ==="
pveversion
echo ""
echo "=== Existing CTs ==="
pct list
echo ""
echo "=== Existing VMs ==="
qm list 2>/dev/null
echo ""
echo "=== Next VMID ==="
pvesh get /cluster/nextid
echo ""
echo "=== Storage types ==="
grep -E "^[a-zA-Z]+:" /etc/pve/storage.cfg
echo ""
echo "=== Local-lvm thin pool (check BOTH root and thin) ==="
# `df` shows root disk only — thin pool can be full even when root has space
echo "--- PVS (VG free) ---"
pvs
echo "--- LVS (thin pool usage) ---"
lvs
echo ""
echo "=== CT templates ==="
ls /var/lib/vz/template/cache/ 2>/dev/null
pveam available 2>/dev/null | head -10
echo ""
echo "=== Host resources ==="
free -h | grep Mem
nproc
cat /proc/cpuinfo | grep -m1 "model name" | cut -d: -f2
df -h /var/lib/vz | tail -1
echo ""
echo "=== Network ==="
grep -E "iface|address|gateway|bridge-ports" /etc/network/interfaces
echo ""
echo "=== PVE cluster ==="
pvecm status 2>/dev/null | head -3
```

**Key read-backs to extract:**
- **PVE version** → `pve-manager/x.y.z/...` — influences `pct` feature flags and template compatibility
- **Next VMID** — used as the container ID; PVE won't create one without an explicit ID
- **Thin pool pressure** — compare `lvs` data% and `pvs` PFree. A thin pool at >85% usage blocks new volumes even if `df` shows free space on the root disk
- **Existing CTs** — note VMIDs, names, status. Avoid IP/subnet collision with the deployment target
- **CT templates** — if no matching template exists, note which distro+version is needed. Templates are downloaded via `pveam download <storage> <template>` or uploaded to `/var/lib/vz/template/cache/`
- **Storage backends** — `dir: local` (filesystem, slow for thin provisioning), `lvmthin: local-lvm` (fast, capacity-constrained), `cifs: Truenas` (network, high latency). Thin LVM is preferred for CTs but may lack space
- **Bridge** — `vmbr0` is the default LAN bridge; note its address/gateway for static IP assignment

**SSH to PVE host from a script/agent context:** The bash `~` tilde character does NOT expand inside variable content assigned with single quotes. A variable like `SSH='ssh -i ~/.ssh/key'` keeps the tilde literal — the SSH client then looks for a file literally named `~/.ssh/key` and fails. Always use `"$HOME/.ssh/key"` when building an SSH command string in a variable.

**When the audit finds no suitable LXC exists and you need to create one for a Docker service**, see `references/proxmox-lxc-docker-build.md` — covers the approved spec pattern (unprivileged, local-lvm, nesting=1, resource envelope) used for this user's homelab micro-services.

**Building an Arch Linux VM from a cloud image** (test VM, dotfiles target, throwaway runner) — see `references/arch-test-vm-from-cloudimage.md`. Covers storage selection (local-lvm thin pool is tight on this host — check first), Arch cloud image download+checksum, qm create+import+cloud-init, full packages.txt repo/AUR install, dotfiles clone+stow+theme bootstrap, verification gates. The packages+dotfiles phases (2–4) are reusable for any fresh Arch install, not just PVE VMs.

### Phase 3: Constraint Detection

Compare host audit output against project requirements and flag every gap:

| Gap Type | What to Check | Action |
|----------|--------------|--------|
| **KVM unavailable** | `/dev/kvm` missing, or host is a VM itself | Report limitation — cannot run libvirt VMs without nested VT |
| **Insufficient RAM** | Compare `free -g` avail vs project minimum | Offer reduced-profile options, or tell user they need more hardware |
| **Insufficient disk** | Compare `df -h` vs project minimum | Recommend external storage or pruning. Thin-provisioning helps but won't fix a hard floor. |
| **Missing packages** | CLI tool MISS list | Translate to target distro (see Phase 4) |
| **libvirtd inactive** | Service not running | Needs `systemctl enable --now libvirtd` + user in `libvirt` group |
| **Missing groups** | User not in `libvirt` / `kvm` groups | Needs `usermod -aG libvirt $USER` + re-login |
| **PVE kernel detected** | `uname -r` contains `pve` | Kernel lacks Linux Audit subsystem (`CONFIG_AUDIT`). CIS benchmark's auditd service will NOT start. Install rules/config anyway — they activate when a standard Debian kernel is booted. Also verify AppArmor/SELinux support separately; PVE kernels may ship with reduced security module support. |
| **LXC container (Docker networking)** | `systemd-detect-virt` returns `lxc` | Docker containers with port mappings (`-p`) may be unreachable from the network even though they respond locally. Root cause: LXC containers lack `iptables`, so Docker relies solely on `docker-proxy` (userland), and the Proxmox host firewall blocks inbound traffic before it reaches the LXC. See `references/docker-proxmox-lxc-networking.md` for diagnostics and fixes. |
| **LXC hardened host, `build: .` Docker apps with gitignored `.env`** | Apps that build from local source carry their secrets only on the origin box (`.env` is gitignored, maybe no repo exists). Deploying to a fresh CIS-hardened host requires shipping the whole project via one-shot rsync (including hidden files), verifying checksums, and NEVER printing secret values. Also: the Hermes container remaps `$HOME`, so SSH/rsync won't auto-discover keys — pass `-i /home/liam/.ssh/id_ed25519_home` explicitly and use `root` (ping is also blocked in-container; probe over SSH/TCP). See `references/self-built-docker-app-deploy-to-hardened-host.md`. |

**Detect LXC container**: Run `systemd-detect-virt`. If it returns `lxc`, the host is a Proxmox **container**, not a VM or bare metal. This affects Docker networking (see constraint table row above), KVM availability (no `/dev/kvm`), and firewall management (Proxmox host firewall controls inbound traffic).

**Detect VM nesting**: Use `systemd-detect-virt` or look for `/dev/mapper/pve-*` paths (Proxmox VMs). KVM nested virtualization is possible but opt-in and often not configured. Report this transparently rather than promising nested VMs will work.

### Network-Exposed First-Run Credentials

For a service whose first start creates a documented/default credential, treat the network boundary as a hard deployment prerequisite rather than a post-start hardening task.

1. **Gate before every first listener.** Before any build/start command that could launch the UI or API, obtain a readback of the authoritative firewall policy proving both service ports are limited to one named administrator source (or another equivalently narrow approved scope). If this proof or control is unavailable, stage source only and leave the ports unbound.
2. **Account for every reachable interface.** Inspect the host address list and active bridge/container networks. A policy verified only on the Proxmox/LXC ingress path does not, by itself, demonstrate that guest-local Docker bridge clients cannot reach a process bound to all interfaces. Require separate denial evidence or enforcement for those paths.
3. **Bootstrap only inside the temporary scope.** Rotate the initial credential immediately, never place its replacement in command output, logs, service units, or task reports, and verify authentication before broadening access.
4. **Persist and release in order.** Create/enable the persistent service only after successful rotation. Verify service ownership, local UI/API responses, and a protected-route denial without credentials. Then replace the temporary single-admin firewall allow with the approved LAN CIDR and re-read the final policy; test from a second LAN device when one is available.

**Completion criterion:** Do not call the deployment complete unless there is evidence for both the restricted bootstrap policy and the final LAN policy, or a documented blocked state with no live listener.

### LAN Control-Plane Applications with Optional Authentication

For a browser UI that can run commands, alter agent configuration, manage services, access files, or proxy a privileged backend, inspect source/manifests before choosing a LAN exposure pattern. Treat it as a control plane, not a dashboard. See `references/web-control-plane-source-audit.md` for the detailed source-audit map and acceptance evidence.

1. **Map every listener and run mode.** Inspect package scripts, production entry point, Docker/Compose port mappings, systemd templates, and dev-server configuration. Record defaults, overrides, bind host, auto-started child backends, proxy targets, and occupied host ports. Never infer that a development command is safe for persistent production use.
2. **Trace the disabled-auth path, not just the login path.** Determine what an empty/missing password does, whether protected routes use a different guard, and whether client IP is derived from spoofable or absent forwarding headers. An optional password that makes requests authenticated or "local" by default is an exposure blocker—not a post-deployment enhancement.
3. **Verify cookie and secret boundaries.** Record cookie flags (`HttpOnly`, `SameSite`, `Secure`), session persistence/TTL, login rate limits, plaintext environment-secret handling, and whether gateway/API tokens are substituted into client bundles. Do not pass a privileged backend token to a UI if the build exposes that variable client-side.
4. **Prefer loopback plus same-origin TLS ingress.** Bind the app to an unused loopback port; terminate HTTPS at an approved reverse proxy on the LAN ingress port; deny direct access to the app and backend ports at the authoritative perimeter. This avoids relying on application CORS and protects credentials in transit. Require the proxy to sanitize forwarded-client headers and add/retain secure-cookie policy where the application does not.
5. **Keep unrelated services out of scope.** If a required/default port is already occupied by an unrelated or in-progress removal service, record only the collision and select/verify a distinct port. Do not identify, stop, reconfigure, or otherwise inspect that workload unless authorized.

**Deployment blocker rule:** No direct `0.0.0.0` HTTP LAN listener for an application with optional authentication, no secure cookie, unverified perimeter policy, or privileged control-plane functions. Leave it loopback-only or do not start it.

### Persistent User-Service Pattern for Single-User LAN Apps

When the operator explicitly authorizes direct LAN deployment and the app must run as an unprivileged persistent service:

1. **Avoid an upstream convenience launcher if it detaches processes or registers the wrong supervisor.** Build/deploy artifacts without launching them, then own lifecycle through one dedicated `systemd --user` unit. Do not create a system service when a user service is required.

#### Broken CLI Installer Failover

When a vendor's `service install` / `init` / `setup` CLI command fails partway through, do not keep debugging their installer. Build the systemd unit manually — the app itself is already known to work (verify with foreground test first). Key traps specific to this failover path:

1. **Foreground-prove before systemd.** Run the exact command the service would run (`npx tool serve`, `node server.js`, etc.) in your shell first. If it fails there, systemd will not help — fix the app/runtime issue before touching systemd. If it works in foreground but not in the unit, the problems are in the unit's environment.
2. **Systemd user units do not inherit your interactive PATH.** A command that works in your shell (`npx`, `node`) will fail with `code=exited, status=127` because systemd's PATH is minimal. Set `Environment=PATH=/path/to/right/node/bin:/path/to/right/npm/bin:...` explicitly, or use absolute paths to every binary.
3. **Multiple Node installs are common.** Check which `node` your shell resolves vs. which one systemd will use. Run `readlink -f $(which node)` and `readlink -f $(which npx)` to find the actual binaries. The system Node (`/usr/bin/node`) may lack features the app needs (e.g., `node:sqlite` built-in requires Node 22+; available only in non-system Node installs like Hermes's bundled Node). Always verify the systemd-scheduled Node version supports required built-in modules before declaring the unit ready.
4. **Use absolute paths to the verified Node binary in `ExecStart=`** (`/home/user/.hermes/node/bin/npx` not `npx`). Set `Environment=PATH=...` so the runtime can find auxiliary tools.
5. **Enable lingering** if the service must survive logout/reboot: `loginctl enable-linger $USER`. Without this, systemd kills all user units when no user session exists.
6. **Verify with `journalctl --user -u <unit> --no-pager`** after restart. Exit code 127 typically means PATH/binary not found; exit code 1 with a Node error means the app itself is failing under systemd's environment.
   - If the upstream Node deployer derives artifacts from `HOME` but invokes `npm` from `PATH`, audit the inherited npm shim before launching. Keep the deployer's target `HOME`, but use a private temporary PATH wrapper only when needed to invoke a verified compatible npm implementation; do not patch upstream or pass an application CLI as Node's entrypoint. Verify native production modules under the exact service Node binary. See `references/node-home-sensitive-builds.md`.
2. **Pre-seed or rotate offline where the application permits it.** Use the app's supported database/models or a documented bootstrap mechanism to create the initial account and replace the known default *before any network listener exists*. Store the replacement in an owner-only local file (`0700` parent directory, `0600` secret file); never put it in a unit, environment dump, command output, log, or report.
3. **Set service-scoped configuration explicitly.** Put non-secret runtime values (ports, application binary/home paths, single-user mode, strict CORS, exact UI origin) in the unit or an owner-only environment file. Keep signing keys and database credentials out of status evidence.
4. **Enable persistence deliberately.** Run `systemctl --user daemon-reload`, `enable`, and `start`; verify user-manager linger when it is needed for survival after logout/reboot. Verify a restart using a separate subsequent health check, because service startup can be asynchronous.
5. **Validate without leaking auth material.** Record only HTTP status codes and boolean assertions: UI success, unauthenticated protected-route denial, old default failure, replacement login success, allowed-origin CORS header present, untrusted-origin CORS header absent, expected listener ownership, and unchanged unrelated listeners.

See `references/networked-single-user-bootstrap.md` for a sanitized implementation and evidence checklist.

### Proxmox VM Egress-Policy Feasibility

When planning Terraform for a VM on an existing Proxmox LAN that must have limited lateral reachability and Internet egress, perform a **network-policy feasibility gate before writing resources**:

1. **Separate configuration from enforcement.** Terraform can declare VM/NIC/Cloud-Init settings and PVE firewall resources; a static IP, gateway, or configured DNS server is not an ACL. State exactly which enforcement happens in PVE, on the switching layer, and on the upstream router/firewall.
2. **Account for bridged same-subnet paths.** A guest on a PVE bridge can exchange Layer-2 traffic with same-subnet peers without using the gateway. Require the VM PVE firewall as a local control and, if the guarantee must not depend on PVE policy alone, switch protected-port/private-VLAN/port ACL evidence.
3. **Make routed egress authoritative upstream.** Require a source-specific router/firewall zone policy that denies internal/VPN/management destinations except named exceptions and permits WAN. Do not represent “public Internet” solely as a short list of IP ranges or claim that PVE rules alone prove it.
4. **Use PVE rules in their supported zone.** Enable both the VM firewall and the virtual NIC firewall flag. Use VM IN/OUT rules only; do not use VM FORWARD rules. Treat nftables/VNet forwarding as a separate tech-preview decision, not a default.
5. **Resolve DNS and IPv6 semantics.** A Cloud-Init nameserver is a preference. Decide plaintext DNS/DoT/DoH/VPN behavior and the secondary resolver policy. Broad direct HTTPS means DoH cannot be reliably distinguished from web traffic without a more restrictive proxy/inspection architecture. Disable IPv6 or design equivalent IPv6 controls before accepting IPv4-only egress policy.
6. **Select and pin a provider only after PVE-version discovery.** Prefer documented VM firewall-options/rules support, record community-vs-vendor status, use a tested exact version, and commit the dependency lock file. Import any existing target PVE firewall collection before Terraform owns it.

Use `references/proxmox-terraform-egress-feasibility.md` for the prerequisite matrix and authoritative source bank.

### Phase 4: Distro Adaptation

Translate Debian/Ubuntu-focused documentation to the target OS:

| Debian Package | Arch Equivalent |
|---------------|-----------------|
| `qemu-kvm libvirt-daemon-system virt-manager` | `qemu-desktop libvirt dnsmasq edk2-ovmf` |
| `terraform` | `pacman -S terraform` (official repos) |
| `ansible` | `pacman -S ansible-core` (add collections via `ansible-galaxy` later) |
| `ansible-lint` | `yay -S ansible-lint` (AUR) |
| `yamllint`, `shellcheck` | `pacman -S yamllint shellcheck` |
| `virsh`, `virt-host-validate` | Part of `libvirt` package |

**Pattern**: Map each Debian package individually — a single `apt install` line may contain packages with different Arch names. Bulk translation of an apt command string misses `qemu-kvm` → `qemu-desktop` differences.

**Debian version-specific package notes**: When adapting scripts targeting a specific Debian release, check for package name differences between versions:

| Package | Debian 12 (Bookworm) | Debian 13+ (Trixie) |
|---------|---------------------|---------------------|
| `docker.io` | Ships without compose plugin | Ships with `docker compose` plugin built in |
| `docker-compose-v2` | Separate package required | **Does not exist** — compose is in `docker.io` |
| `python3-venv` / `python3-pip` | Available | Available (same) |
| `fail2ban` (sshd jail) | Works with `/var/log/auth.log` (rsyslog ships auth by default) | Requires `backend = systemd` in `/etc/fail2ban/jail.local` — Debian 13 ships without rsyslog auth logging by default |
| `ssh` (non-default port) | `Port X` in sshd_config switches listener | Debian 13's `ssh.socket` (systemd socket activation) listens on 22 and ignores `sshd_config`'s Port directive. Fix: `systemctl disable --now ssh.socket; systemctl enable --now ssh.service` |

Run `apt-cache policy <package>` on the target to verify availability before scripting.

**AUR warning**: Some tools (`ansible-lint`, potentially `terraform`) may be AUR-only. Advise user to install an AUR helper first: `sudo pacman -S --needed git base-devel && git clone https://aur.archlinux.org/yay.git && cd yay && makepkg -si`

### Phase 4b: Same-Distro Version Matching (CIS Benchmarks)

When the target runs a distro version that has no published CIS benchmark (e.g., Debian 13 Trixie, released mid-2025, won't have a CIS guide until at least mid-2026), apply the nearest available version's rules:

| Target OS | Use CIS Benchmark For | Confidence |
|-----------|----------------------|------------|
| Debian 13 (Trixie) | Debian 12 Level 1 | High — nearly identical package names and config paths |
| Debian 12 (Bookworm) | Debian 12 (published) | Exact match |
| Ubuntu 24.04 | Ubuntu 22.04 or 20.04 | Medium — verify firewall and init system |
| Debian 11 (Bullseye) | Debian 11 (published) or 12 | High |

**Rule of thumb:** If major version delta ≤ 2 and they share init system, package manager, and firewall, the adaptation is safe.

Before applying, audit: `apt-cache policy <package>` for existence, verify config file paths, check service names with `systemctl`. See the dedicated `cis-benchmark-adaptation` skill for the full workflow and Pitfalls section.

### Phase 5: Deployment Phase Plan

Present a phased plan as a table with risk levels:

| # | Phase | Description | Auto/Manual | Risk |
|---|-------|-------------|-------------|------|
| 1 | **Host Bootstrap** | Packages, libvirt enable, user groups, KVM check | Auto | Low |
| 2 | **Environment** | Storage pool, ISO staging, .env, SSH key, cloud images | Auto | Medium |
| 3 | **Terraform** | init → plan → review → apply | Auto w/ approval | **High** |
| 4 | **Manual Install** | OPNsense wizard + Windows installs (VirtIO, static IPs) | **User** | — |
| 5 | **Ansible** | Inventory gen, collections, vault, playbooks | Auto w/ approval | Medium |
| 6 | **Validation** | Network, DNS, AD, certs, Wazuh, Zabbix, firewall isolation | Auto | Low |

**Approval gates**: Terraform apply (destructive — creates VMs), Ansible playbook runs (changes config), destructive operations (destroy/delete).

**Use clarify for mode selection**: After presenting the plan and audit, use `clarify` with choices (interactive vs auto, which resource profile to use) rather than guessing. A clarification timeout or an absent response is **not approval** for a destructive, production, security-sensitive, or irreversible action. Leave the task blocked until the user explicitly follows up with authorization; never convert a timeout into a "best judgement" approval.

### Docker Application Production Preflight: Compose, Database, and Ingress Alignment

Before deploying a Dockerized application to production, establish the **actual running topology** rather than trusting a documented overlay:

1. Capture the current Compose project/service/container identities, published ports, volumes, health checks, active listeners, and worktree status.
2. Compare the active stack with every documented production overlay. Treat a mismatch in reverse-proxy presence, published ports, hostname/TLS path, or environment mode as a deployment blocker until the operator explicitly chooses the target topology.
3. Inspect the database schema before replacing the app. If the release needs a new table or index on an existing volume, confirm whether startup runs migrations. Never assume `init.sql` applies to an existing database volume.
4. For an approved production schema change, create a scoped recoverable database/schema backup first; apply only the reviewed, idempotent migration; verify metadata such as table/index presence without dumping production records. Do not reset volumes, run broad migration directories, or run retention cleanup as part of deployment.
5. Rebuild/recreate only the target application service. Preserve unrelated containers, volumes, proxy/firewall configuration, and secrets. Validate the intended listener, a local unauthenticated UI response, and denial from a protected route without logging bodies, cookies, or tokens.
6. If a source build is blocked by an incomplete UI feature that needs a backend capability, do not fabricate a client-side substitute merely to deploy. Add the least-privilege server contract, safe DTO, and mocked failure-boundary tests first.

### Phase 5b: Service Deployment Acceptance Gate

For any persistent web/service deployment, do not call the deployment complete just because a build or installer command returned successfully. Before reporting an access URL, verify the *actual target runtime* in the same execution window:

1. **Unit persistence** — read `systemctl --user show <unit>` (or system scope as applicable) and require `ActiveState=active` plus `UnitFileState=enabled`.
2. **Runtime identity** — inspect the unit `ExecStart`, effective environment, and working/runtime paths. Build/source paths can differ from the installed runtime path; validate the process that systemd actually launches. For Node services, also require native production modules to load under that exact Node binary before declaring the runtime viable. A parent runner can exit `0` after a failed child initialization, which prevents `Restart=on-failure` from retrying; therefore a successful `systemctl start` alone is never readiness evidence.
3. **Container runtime-closure gate** — before replacing a live container, inspect the final Dockerfile/runtime image against the server entry point and its transitive runtime imports. A frontend build passing does not prove a TypeScript/Node server can resolve imports in a slim runtime stage. In particular, when the runtime stage copies only `server/` and `dist/`, block deployment if server code imports a module under an uncopied path such as `src/`. Validate an isolated image start/readiness check where feasible; otherwise treat an unresolved copy/import mismatch as a release blocker before recreating the live service.
4. **Listener ownership** — use `ss -ltnp` and verify the intended process owns each expected port; confirm no port collision. For Docker-published ports, also record `docker port <container>` and the container identity, since host tools can omit process details under restricted permissions.
5. **Functional probes** — make an unauthenticated local HTTP request to the UI and a protected API route. Require the expected success response for the UI and the expected authentication denial for the protected route. For a WebSocket-only protected route, a plain HTTP GET can correctly return `404` because no upgrade handler is selected; use a standards-compliant, credential-free WebSocket upgrade handshake and require `401` before treating it as an auth failure. Do not include tokens, cookies, or response bodies in evidence.
   - Test CORS as header assertions, not only status assertions: the trusted UI origin must receive the exact `Access-Control-Allow-Origin` value, while an untrusted origin must receive no allow-origin header. A strict CORS implementation may reject the latter with a `4xx` or `5xx`; header absence is the security requirement.
5. **Restart proof** — restart only the newly deployed service, then repeat the active-state, listener, and HTTP checks. Never restart unrelated production services merely for validation.
6. **Independent acceptance** — when a previous attempt failed, output claims conflict, or the service is security-sensitive, have a separate read-only validator repeat items 1-4 before delivery.

**Do not report the URL as ready** until these checks pass. If a build succeeds but the service is disabled, inactive, or has no listener, classify deployment as failed/blocked and investigate the service runtime instead of relying on build output.

For Node native-addon failure diagnosis and a source-preserving deployed-runtime repair, see `references/native-node-addon-runtime-repair.md`. For TypeScript Docker crash-loop recovery caused by runtime import closure or omitted interpreter dependencies, see `references/node-typescript-docker-runtime-recovery.md`.

### Phase 5c: Approved Application Teardown

When the user asks to remove a deployed application, treat it as a scoped destructive operation rather than an inverse install command.

1. **Enumerate the approved scope**: exact service unit, enablement symlink, runtime/data directory, credentials, and source checkout. Ask whether source should be retained if the request is ambiguous.
2. **Stop and disable only the target unit** before deleting its runtime. Remove only the named unit and its enablement symlink, then reload the relevant systemd manager.
3. **Delete only explicitly approved paths.** Do not use broad name matching or remove shared framework state, profile directories, dashboards, containers, firewall rules, or unrelated services.
4. **Prove the teardown**: target unit absent/unloaded, target ports have no listener, all approved paths absent, and unrelated services that share the host remain active and healthy.
5. **State data loss clearly**: runtime databases, tokens, and generated credentials under an approved application-data directory are unrecoverable after deletion unless separately backed up.

### Phase 6: Target Host Checklist

When the user says "show me what to prepare," generate a concrete checklist:

1. **Hardware verification** — exact RAM/disk/CPU minimums
2. **Package install commands** — copy-paste ready for the target distro
3. **Download list** — ISOs, cloud images, with URLs and exact filenames
4. **SSH key setup** — `ssh-keygen -t ed25519` if not yet created
5. **Storage layout** — the pool directory structure the project expects
6. **VM startup order** — dependency order
7. **Reference to manual steps docs** — point at the project's own docs/manual-steps.md

Format as copy-paste ready — the user should be able to hand it to someone running the target machine.

### Key Techniques

- **Batch independent reads**: Read project files in one parallel batch. Do not serialize.
- **Phase-gated delivery**: Present the FULL plan first, then start Phase 1. Never start executing without the user knowing the full scope.
- **Constraint reporting**: Lead with the showstopper (KVM missing, not enough RAM) — don't bury it in a list of OKs.
- **Honest assessment**: If the host is a VM itself, say so directly. Don't offer workarounds that won't work. The best answer may be "this machine can't run this — here's what you need."

### Transactional Config Deployment (Candidate-First)

For any config-driven service where a bad config can render the service unstartable (Zabbix Agent, Nginx, systemd services with environment files), use the candidate-first deployment pattern to guarantee the service never ends up stopped:

1. **Backup every target file** before any modification. Track which files existed and which are newly created — the rollback path differs for each.
2. **Build the candidate config in a temp directory.** Include any built-in repair of known broken patterns (e.g., removing known-bad legacy lines from prior failed deployments) as part of the candidate build step, not as a separate preflight.
3. **Pre-validate the candidate** BEFORE installing it. Use the service's own validation tool (`-T`, `nginx -t`, `systemd-analyze verify`) against the candidate in temp.
4. **Install files atomically** — write new files, then copy/rename the candidate over the live config in one step. Validate the LIVE config again after install (sometimes the real paths differ from temp).
5. **Restart the service** and wait for the expected state (Running). Never just issue Restart-Service and move on — wait with a timeout.
6. **Functional test with output parsing** — run a real key/endpoint and parse the output (not just exit code). For JSON-returning commands, parse the JSON and assert structure. For numeric values, assert the value is numeric.
7. **On ANY failure, rollback guarantees:**
   - Restore each backup independently (one try/catch per file, so one corrupted restore doesn't skip the rest)
   - Delete files that were newly created (didn't exist before the run)
   - Ensure the service is running — start it if it was running before, verify with a wait
   - Never leave the service stopped or unstartable
8. **Cleanup temp and backup directories** (backup dir can be preserved until the user confirms success).

**ANSI/UTF-8 safe handling:** When reading config files that may be legacy Windows-1252/ANSI (common on old Windows servers), use a strict UTF-8 decoder with `throwOnInvalidBytes=$true`. Catch `DecoderFallbackException` and fall back to `[System.Text.Encoding]::Default` with a logged warning. Always write back as UTF-8 no BOM — never write ANSI output.

**File-tracking for rollback:** Before modifying, record three sets:
- Files that existed → will be backed up and restored
- Files that didn't exist → will be deleted on rollback (these are `$newFiles`)
- Files existing at the destination target → the install step always writes to these paths, but rollback and backup semantics differ per prior existence

**Rollback independence:** Use a loop over each backup file with its own try/catch, not one big try/catch around all restores. A corrupt backup should not prevent the remaining 99% of files from being restored.

**Functional test depth:** For commands that return structured data (JSON, XML), parse and validate the structure rather than checking exit code alone. A `zabbix_agent2 -t discovery` that returns JSON with `ZBX_NOTSUPPORTED` still exits 0 — the exit code says the parser ran, not that it got a valid result. Validate the actual output content.

**Template for PowerShell:** This pattern translates directly to a `try { ... } catch { ... } finally { cleanup }` structure. The `catch` block runs `Restore-All` then `Ensure-AgentRunning`. Never rely on `finally` for rollback — `finally` runs during `catch` already, but your rollback logic should be in the `catch` to preserve the error message.

See also `zabbix-monitoring` skill's `references/zabbix-agent-include-repair.md` for a companion post-failure repair workflow (when no backup exists).

### Root-Owned HTTPS Ingress for an Unprivileged App

Use this pattern only after explicit approval when an unprivileged loopback-only application needs TCP 443. It preserves a privilege boundary: the app remains user-owned and loopback-only; a dedicated root-owned proxy is the only LAN-facing component.

1. **Do not elevate user-owned proxy assets.** A root system service must never execute a binary, unit, or config that the application user can modify. Do not solve privileged-port binding by adding broad file capabilities to a user-writable proxy binary.
2. **Create a distinct root-owned trust domain.** Put the proxy binary (or a verified system package), config, unit, logs, TLS/PKI state, and writable state directories under root ownership. Use restrictive modes; root must validate the copied configuration before enabling it.
3. **Constrain the listener and upstream.** Bind the exact approved LAN address on `:443`, not `0.0.0.0`; disable unapproved HTTP/`:80` redirects; do not expose the proxy administration API on the LAN; allow one explicit loopback upstream such as `127.0.0.1:9302` only.
4. **Keep every backend loopback-only.** Verify application, API, bridge, gateway, and staging proxy listeners remain on `127.0.0.1`. Probe the host LAN address for each backend port and require connection refusal.
5. **Validate functional isolation.** Require HTTPS login response, protected-route denial without a session, successful authenticated flow without logging secrets, exact listener ownership, and a restart test of only the new proxy unit. Also re-check unrelated host services remain healthy.
6. **Report certificate and perimeter limitations.** For an internal CA certificate, tell the user that clients must trust the CA. If the Proxmox/upstream firewall is absent or unverified, disclose the direct-LAN exception and confirm no firewall, NAT, or port-forward rule was created or changed.

## Pitfalls

- **Don't assume bare metal** — Check with `systemd-detect-virt` or `/dev/mapper/pve-*`. Many "Arch" setups are Proxmox VMs.
- **Map package-by-package, not command-by-command** — A single `apt install qemu-kvm libvirt-daemon-system virt-manager` needs three individual Arch lookups because `qemu-kvm` → `qemu-desktop` vs `qemu-full`.
- **Don't claim full automation** — OPNsense and Windows installs are always manual. Flag them upfront.
- **libvirt group requires re-login** — `usermod -aG libvirt` needs a new login session or `newgrp libvirt`.
- **Thin provisioning masks actual disk pressure** — Report both thin-use and max allocation.
- **One approval per phase** — Don't ask on every sub-step. Batch Terraform plan + apply into one gate.
- **Debian 13 `ssh.socket` overrides `sshd_config` Port** — systemd socket activation listens on 22 regardless of the Port directive. On any Debian 13+ target, disable ssh.socket and enable ssh.service when using a non-standard SSH port.
- **`free -g` rounds down** — 14.6 GiB shows as 14. Use `free -h` for user-facing display but `free -g` for threshold checks.