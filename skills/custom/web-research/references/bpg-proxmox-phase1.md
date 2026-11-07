# bpg/proxmox Phase-1 Research Notes (2026-08)

Use this as a starting evidence bank for read-only design research; re-check releases and current docs at execution time.

## Provider and PVE compatibility

- Latest retrieved official bpg/proxmox GitHub release: `v0.111.1`, published 2026-07-03. The provider is still `0.x` and its README says minor-version backward compatibility is not guaranteed. Pin an exact reviewed release only after verifying the target PVE version.
  - https://github.com/bpg/terraform-provider-proxmox/releases/tag/v0.111.1
  - https://github.com/bpg/terraform-provider-proxmox/blob/main/README.md
- Current bpg README: PVE 9.x is its production requirement; PVE 8.x is supported with limited/non-priority support; PVE 7.x is unsupported. Do not infer compatibility until the actual PVE version, patch level, API/TLS setup, and cluster/HA state have been read.

## Schema facts to cross-check against PVE semantics

- `proxmox_virtual_environment_vm` provides `agent`, `initialization`, and `network_device` blocks. `network_device.firewall` is only a per-NIC firewall-participation flag (default false), not a VM firewall policy or rule block.
- VM firewall configuration is managed by separate resources:
  - `proxmox_virtual_environment_firewall_options` targets a VM with `node_name` + `vm_id` and contains `enabled`, input/output policies, DHCP/IP/MAC/NDP/RA options, and log levels.
  - `proxmox_virtual_environment_firewall_rules` targets a VM with `node_name` + `vm_id`; its generic rule schema accepts `in`, `out`, and `forward`.
- The schema acceptance of a value is not sufficient proof that it is valid for every PVE scope. Proxmox documents VM/CT zones as IN/OUT-only; `FORWARD` is for host/VNet paths. Never select a generic provider enum for a scope without validating the platform documentation.
- bpg naming to preserve in later work: `initialization`, not legacy `cloud_init`; `network_device.enabled` is deprecated.
  - https://registry.terraform.io/providers/bpg/proxmox/latest/docs/resources/virtual_environment_vm
  - https://registry.terraform.io/providers/bpg/proxmox/latest/docs/resources/virtual_environment_firewall_options
  - https://registry.terraform.io/providers/bpg/proxmox/latest/docs/resources/virtual_environment_firewall_rules
  - https://registry.terraform.io/providers/bpg/proxmox/latest/docs/guides/upgrade

## Firewall design boundary

- PVE requires the VM firewall option and per-interface firewall flag for VM filtering. Its firewall docs state VM/CT zones cannot use FORWARD.
- Forward/VNet rules require the nftables-based `proxmox-firewall`; stock `pve-firewall` ignores forwarded/VNet rules. The docs currently call the nftables backend technology preview, not suitable for production.
- A Linux bridge behaves as a virtual switch; VM IN/OUT rules do not themselves create a routed/VLAN isolation boundary. For a policy such as “Internet but no other internal networks,” explicitly inventory every internal IPv4/IPv6 CIDR and validate the upstream routing/egress-control boundary.
- PVE firewall rule fields are L3/L4 (address/protocol/port). General TCP/443 permits cannot distinguish ordinary HTTPS from DoH, VPN, or proxy tunneling.
  - https://pve.proxmox.com/pve-docs/chapter-pve-firewall.html
  - https://pve.proxmox.com/pve-docs/pve-network-plain.html

## Kali image and guest-agent facts

- Kali's `genericcloud` image type is intended for virtualized environments; `nocloud` explicitly lacks cloud-init. Kali's cloud documentation shows cloud-init installation and systemd enablement for custom cloud images.
- Kali's QEMU package page identifies `qemu-guest-agent` as the guest-side agent and provides its package installation. Validate the exact selected image’s cloud-init and qemu-agent service state during the approved test phase; do not assume the package is preinstalled.
- Verify the image checksum *and* the signed `SHA256SUMS` file. Kali documents verifying `SHA256SUMS.gpg` with archive key fingerprint `827C 8569 F251 8CC6 77FE CA1A ED65 462E C8D5 E4C5` before accepting the checksum.
  - https://gitlab.com/kalilinux/build-scripts/kali-cloud
  - https://www.kali.org/docs/cloud/digitalocean/
  - https://www.kali.org/tools/qemu/
  - https://www.kali.org/docs/introduction/download-images-securely/
