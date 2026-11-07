# Local Zabbix Filesystem Inventory

When someone asks "find everything about Zabbix on this machine" or
"where are my Zabbix files," this reference provides a single source of
truth — the full map of Zabbix-related paths on this workstation.

## How this was built

The canonical AI-Wiki at `/home/liam/Resource/AI-Wiki/` was empty (only a
README.md skeleton). A recursive content + filename search across the entire
home directory found 76+ files across 15+ locations. This file consolidates
those results so future sessions don't have to rediscover them.

## Server IP Map

| IP | Hostname | Context |
|----|----------|---------|
| `10.1.2.61` | production Zabbix server | NOMMA production — referenced in deployment PS1 scripts |
| `10.1.2.98` | Zabbix server (AD DC) | NOMMA-ZABBIX AD monitoring deployment docs |
| `10.10.20.21` | `ZABBIX01` | cyber-homelab servers network |
| `10.10.10.11` | `ZABBIX01` | cyber-homelab management network |
| `10.1.0.115` | `DC2023` | NOMMA domain controller (monitored host) |

**DNS:** `zabbix01.corp.lab` → `10.10.20.21` (cyber-homelab)

## Port Map

| Port | Protocol | Purpose |
|------|----------|---------|
| 10050 | TCP | Agent (passive checks, inbound) |
| 10051 | TCP | Server/trap (active agent checks) |
| 443 | TCP | Zabbix web dashboard (Apache HTTPS) |

## Project Locations (canonical copies)

### 1. cyber-homelab (infra-as-code homelab)

**Primary:** `/home/liam/Projects/cyber-homelab/`
**Mirror:** `/home/liam/cyber-homelab/` (same content)

Key paths:
- `ansible/roles/zabbix_server/` — Full Ansible role: PostgreSQL + Apache + Agent 2
- `ansible/roles/zabbix_agent/` — Agent 2 installer for Debian and Windows
- `ansible/group_vars/all/vault.yml` — Encrypted vault with all DB/PSK credentials
- `docs/security/zabbix-database-credentials.md` — Password management spec
- `docs/ip-address-plan.md` — ZABBIX01 at 10.10.20.21 and 10.10.10.11
- `docs/architecture.md` — ZABBIX01: 2 vCPU, 4 GB RAM, 35 GB, Debian VM
- `docs/resource-plan.md` — Always-on in normal profile
- `docs/firewall-matrix.md` — Clients → Zabbix (TCP 10050), Mgmt → Zabbix (TCP 443)
- `docs/validation.md` — `zabbix_get -s 10.10.10.10 -k system.hostname`
- `docs/backup-restore.md` — Weekly `mysqldump`
- `docs/deployment.md` — Terraform + Ansible with cloud-init
- `docs/manual-steps.md` — Lists browser-based Zabbix config as post-deploy manual step

### 2. NOMMA-ZABBIX (production AD monitoring)

**Primary:** `/home/liam/Projects/NOMMA-ZABBIX/`
**Archive:** `/home/liam/Area/Area/NOMMA/NOMMA-ZABBIX/`

Zabbix 7.2, Agent 2, PSK-based. AD monitoring pack:
- `templates/windows/active-directory/` — YAML templates (Minimal + Replication)
- `scripts/windows/active-directory/` — PowerShell health-checks
- `agent/windows/active-directory/` — UserParameter config
- `docs/windows/active-directory/deployment.md` — DC2023 setup: PSK, host config
- `docs/windows/active-directory/validation.md` — `zabbix_get` + `repadmin` checks

### 3. NOMMA-SCRIPTS (PowerShell deployment scripts)

**Primary:** `/home/liam/Projects/NOMMA-SCRIPTS/powershell/Zabbix/`
**Secondary:** `/home/liam/Projects/Projects/NOMMA-SCRIPTS/powershell/Zabbix/`
**Archive review:** `/home/liam/Archive/NOMMA-SCRIPTS-review/powershell/Zabbix/`

7 scripts:
- `Install-ZabbixAgent2-PSK.ps1` — Full interactive install with MSI download
- `Install-ZabbixAgent2-PSK-Action1.ps1` — Action1-compatible full install
- `Deploy-ZabbixAgent2-PSK-Action1.ps1` — PSK-only config on existing agent
- `Setup-ZabbixAgent2ScriptFolder.ps1` — Clones monitoring repo, copies scripts
- `Test-ZabbixHyperV-Action1.ps1` — Hyper-V collector validation
- `Repair-ZabbixHyperVCollector-Action1.ps1` — Download + fix collector timeout

Server target in all scripts: `10.1.2.61`

### 4. Zabbix Hyper-V Monitoring (standalone template)

**Primary:** `/home/liam/Projects/zabbix-hyperv-monitoring/`
Zabbix 7.4, standalone Hyper-V + Replica monitoring (no failover clustering).
- `template/template_hyperv_standalone_replica_nomma.yaml`
- `scripts/Get-ZabbixHyperV.ps1` — PowerShell 5.1 collector
- `agent/userparameter_hyperv.conf`
- `docs/TROUBLESHOOTING.md`

### 5. Archived AD/DHCP/DNS monitoring pack

**Primary:** `/home/liam/Archive/project/zabbix-windows-ad-dhcp-dns-monitoring/`
Zabbix 6.0 LTS+. 4 templates + 9 PowerShell scripts for AD DS, DHCP, DNS, role health.

### 6. Archived Obsidian notes

**Primary:** `/home/liam/Archive/Projects-backup-20260709-033114/Depoly Zabbix at NOMMA/`
- `Depoly Zabbix at NOMMA.md` — Skeleton project note
- `Zabbix Monitoring Windows Server .md` — 30+ DC monitoring items table
- `CPU temp monitoring with zabbix.md` — `lm_sensors` + UserParameter guide

### 7. Zabbix source tree

**Primary:** `/home/liam/Resources/src/zabbix-7.4/`
Upstream source, including `templates/os/windows_agent_active/` (97 KB YAML).

### 8. Hermes skills

| Path | Purpose |
|------|---------|
| `~/.hermes/profiles/orchestrator/skills/devops/zabbix-monitoring/` | This umbrella skill — build/maintain monitoring packs |
| `~/Resource/hermes/code-reviewer/skills/devops/zabbix-template-maintenance/` | Fix template schema mismatches (7.4.11) |
| `~/Resource/hermes/code-reviewer/skills/devops/zabbix-troubleshooting/` | Alert/notification troubleshooting |
| `~/Resource/hermes/code-reviewer/skills/github/github-workflows/references/zabbix-agent2-script-folder.md` | Agent 2 PS1 deployment pattern |

## Discovery methodology (for when a user says "find X in my wiki")

If the canonical wiki / vault is empty for a topic, use this multi-pronged
approach rather than stopping at the empty result:

1. **Search the wiki** for the topic in filenames AND content
2. **Verify the directory structure** (`ls -R`) — don't trust a single empty result
3. **Check git history** — is the repo just a skeleton with one commit?
4. **Broaden to filesystem** — `rg -ril '<topic>' ~/` and `find ~/ -iname '*<topic>*'`
5. **Read all discovered files** — capture their key content, not just their paths
6. **Map the relationships** — which project is canonical vs archive, test vs prod
7. **Check daily notes** — Obsidian daily notes often surface production issues
8. **Check Hermes skills** — skills may reference the topic with supporting files