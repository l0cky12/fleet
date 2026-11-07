# Active Directory Domain Controller Monitoring

Used with the `zabbix-monitoring` skill for AD monitoring packs.

## Default Layout

When creating a new AD monitoring pack, use this folder structure:

```
Active Directory/
├── Scripts/
│   └── AdHealth.ps1
├── Docs/
│   ├── deployment.md
│   └── validation.md
├── Agents/
│   └── active-directory.conf
└── Templates/
    ├── template_windows_active_directory_minimal.yaml
    └── template_windows_active_directory_replication.yaml
```

## Targets

- Windows Server 2022 Domain Controllers
- Zabbix 7.2 + Zabbix Agent 2

## Key Ports

| Port | Service |
|------|---------|
| 389 | LDAP |
| 636 | LDAPS |
| 3268 | Global Catalog |
| 3269 | Global Catalog SSL |
| 88 | Kerberos |
| 464 | Kerberos Password Change |
| 53 | DNS |
| 123 | NTP |
| 135 | RPC Endpoint Mapper |
| 445 | SMB |

## Key Services

- AD DS (NTDS)
- DNS Server
- DFSR (Distributed File System Replication)
- Netlogon
- KDC (Kerberos Key Distribution Center)
- Windows Time (W32Time)

## Templates

### Minimal template

- Monitors: AD DS, DNS, DFSR, Netlogon, KDC, Windows Time, SYSVOL/NETLOGON shares, local AD DNS resolution, LDAP/Kerberos TCP reachability, narrow DFSR/DNS event IDs, LDAP activity trends
- Does NOT alert on: all event-log errors, user logons, every NTDS counter
- Link alongside the official `Windows by Zabbix agent` template

### Replication template

- Only link after the domain has 2+ DCs and normal replication has been verified
- Monitors replication health, DFSR backlog, replication latency

## Reference Repo

The [NOMMA-ZABBIX](https://github.com/l0cky12/NOMMA-ZABBIX) repo contains a working example of this structure.