# Proxmox Terraform egress-policy feasibility

Use this reference for read-only feasibility/design work where a QEMU VM must remain on an existing LAN subnet but have narrowly controlled lateral access and general Internet egress.

## Decision model

Treat these as separate planes; never substitute one for another:

1. **VM declaration (Terraform/PVE):** VM, disk, bridge/VLAN attachment, static Cloud-Init address/gateway/DNS when the guest image supports Cloud-Init.
2. **PVE local guardrail:** enable the firewall both on the VM and its `net0` NIC; use VM IN/OUT rules and source-IP anti-spoofing.
3. **Same-subnet layer-2 containment:** a guest on a bridged `/24` can ARP and exchange frames with peers without hitting the gateway. PVE VM firewall can provide a local enforcement layer; switch protected-port/private-VLAN/port ACL controls are required if the guarantee must survive PVE policy disablement/change.
4. **Authoritative routed egress:** an upstream firewall/router must classify the VM's traffic by source and interface/zone, deny all internal/VPN/management routes except approved peers, and permit WAN. Do not treat a short RFC1918 block list as a full definition of “public Internet.”

## PVE-specific rule cautions

- PVE documents two enablement conditions: the VM firewall must be enabled and the individual virtual NIC must have its firewall flag enabled.
- VM/CT firewall zones accept **IN** and **OUT**, not **FORWARD**. Do not use VM forward rules as enforcement. VNet forward rules require `proxmox-firewall`/nftables; PVE documents that backend as tech preview and not production-suitable.
- Use default-deny egress with ordered exceptions. Include an explicit IPv6 decision: disable it or apply an equivalent policy. IPv6/SLAAC/DHCPv6 can otherwise bypass IPv4-only rules.
- When Terraform will manage an existing PVE firewall rule collection, import existing target rules first; avoid taking ownership of datacenter/node rules for a one-VM change without explicit scope approval.

## DNS policy is not just a nameserver setting

- Configuring `9.9.9.9` through Cloud-Init makes it a guest preference, not a hard control.
- Plain DNS enforcement means allow UDP/TCP 53 only to the approved resolver(s), then deny DNS port 53 elsewhere. Decide whether the approved service's documented secondary resolver is allowed.
- If direct HTTPS Internet is broad, the network cannot reliably distinguish web HTTPS from DNS-over-HTTPS. Strict “all DNS only through this resolver” requires a restrictive proxy/TLS-inspection or controlled-resolver design and an explicit DoH/DoT/VPN decision.

## Terraform provider selection

- Prefer an actively tested provider that explicitly documents QEMU VM, VM firewall options, VM firewall rules, and IP sets/security groups. Pin an exact provider version after checking the target PVE major version; commit Terraform's lock file.
- Do not call a community provider “official Proxmox.” State its maintenance and PVE compatibility boundaries. Confirm PVE version before selecting a release, especially if it is not the provider's primary supported major version.

## Read-only prerequisite checklist

- PVE version, node/cluster identity, bridge, VLAN, and firewall-rule ownership.
- Static VM IP/CIDR/gateway/address reservation; approved destination host and ports.
- Router/firewall zones, route/NAT path, policy ownership, internal/VPN prefixes, and switch-isolation capabilities.
- IPv6 and DNS protocol/strictness decisions.
- Kali/template or ISO source, checksum, install automation method, storage, VMID, compute, and management ingress.
- Terraform state backend, TLS trust, and least-privilege PVE API-token scope. Keep secrets out of source/state output where possible.

## Authoritative sources

- Proxmox firewall: https://pve.proxmox.com/pve-docs/chapter-pve-firewall.html
- Proxmox networking: https://pve.proxmox.com/pve-docs/pve-network-plain.html
- Proxmox SDN: https://pve.proxmox.com/pve-docs/chapter-pvesdn.html
- HashiCorp provider requirements: https://developer.hashicorp.com/terraform/language/providers/requirements
- Quad9 services: https://docs.quad9.net/services/
- Quad9 DNS protocol FAQ: https://docs.quad9.net/FAQs/
