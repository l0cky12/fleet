# Cyber Homelab — Arch Linux Deployment Audit (2026-07-24)

Concrete example of the `infrastructure-deployment-readiness` workflow applied to the cyber-homelab project.

## Project

- **Repo**: `/home/liam/Projects/cyber-homelab`
- **Type**: Terraform + Ansible + manual OPNsense/Windows installs
- **8 VMs**: OPNsense01, DC01, WIN11-01, WAZUH01, ZABBIX01, WEB01, PROXY01, ATTACK01
- **6 networks**: Management (10.10.10.0/24), Servers, Clients, Attackers, DMZ, Simulated WAN

## Resource Requirements

| Resource | Required |
|----------|---------:|
| RAM | 48 GB (44 GB VMs + 4 GB host) |
| CPU | 16 cores (26 vCPUs allocated, 1.6:1 overcommit) |
| Disk | 400 GB (375 GB thin-provisioned) |
| Software | KVM/libvirt, Terraform >= 1.5, Ansible >= 9.0, ansible-lint, yamllint, shellcheck |

## Host Audit Discovery

The "Arch Linux" machine was actually a **Proxmox VM** (detected via `/dev/mapper/pve-vm--145--disk--0`):

| Check | Result |
|-------|--------|
| /dev/kvm | MISSING (no nested KVM) |
| RAM | 14 GB (vs 48 GB required) |
| Disk | 226 GB, 114 used (vs 400 GB required) |
| libvirtd | Inactive |
| libvirt group | User not in group |
| terraform | ✅ Installed |
| ansible | ✅ Installed |
| ansible-lint | ❌ Missing |
| yamllint | ❌ Missing |
| shellcheck | ❌ Missing |

**Outcome**: Machine cannot run the homelab. User chose to deploy on a proper bare-metal host. Generated a target-host prep checklist.

## Arch Translation Table Used

| Debian/Ubuntu | Arch |
|---------------|------|
| apt install qemu-kvm libvirt-daemon-system virt-manager | pacman -S qemu-desktop libvirt dnsmasq edk2-ovmf |
| apt install terraform | pacman -S terraform (official repos) |
| apt install ansible | pacman -S ansible-core (add collections via ansible-galaxy) |
| apt install ansible-lint | yay -S ansible-lint (AUR) |
| apt install yamllint shellcheck | pacman -S yamllint shellcheck |
| systemctl enable --now libvirtd | Same (Arch uses systemd) |

## Files Read During Audit

- `README.md` — Architecture table, host requirements, networks, quick start
- `Makefile` — check-host, terraform-init, ansible-check targets
- `.env.example` — LIBVIRT_URI, ISO paths, SSH key, storage pool
- `docs/architecture.md` — Topology diagram, 6 networks, VM dependency map
- `docs/resource-plan.md` — 3 operating profiles (Normal/Full/Minimal), startup order
- `docs/ip-address-plan.md` — Full subnet + static IP table, DNS records
- `docs/deployment.md` — Step-by-step: prerequisites, Terraform, manual installs, Ansible, validation
- `docs/manual-steps.md` — OPNsense interface assignment, Windows install guides, WinRM, CA backup
- `docs/validation.md` — Pre/post-deployment checks, firewall isolation tests
- `terraform/versions.tf` — Terraform >= 1.5, dmacvicar/libvirt ~> 0.7, hashicorp/cloudinit ~> 2.3
- `terraform/variables.tf` — libvirt_uri, ISO paths, cloud image paths, ssh_public_key, vm_resources
- `terraform/main.tf` — Linux VMs via module, OPNsense manual ISO, Windows ISO attachments
- `ansible/requirements.yml` — 6 collections (ansible.windows, community.windows/general/crypto/postgresql, microsoft.ad) + 2 roles (geerlingguy.nginx, geerlingguy.certbot)
- `scripts/bootstrap-host.sh` — Prerequisite check script (install + verify pattern)