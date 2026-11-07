# Windows Zabbix Agent 2 PSK Deployment

Used with the `zabbix-monitoring` skill for Windows Agent 2 deployment with PSK encryption.

## MSI install troubleshooting

If the MSI fails with exit code 1603 (fatal error), see `references/msi-1603-troubleshooting.md` for the full diagnostic checklist covering the 6 most common causes: missing admin rights, stale registry keys, truncated downloads, unsupported OS version, stale service/processes, and SYSTEM permission issues.

## NOMMA-SCRIPTS Scripts

**Location:** `powershell/Zabbix/` in [l0cky12/NOMMA-SCRIPTS](https://github.com/l0cky12/NOMMA-SCRIPTS)

| Script | Coverage | When to use |
|--------|----------|-------------|
| `Install-ZabbixAgent2-PSK.ps1` | MSI download + install + PSK + config + firewall + verify | Fresh install on a new server (interactive PowerShell) |
| `Install-ZabbixAgent2-PSK-Action1.ps1` | MSI download + install + PSK + config + firewall + verify (Action1-compatible) | Fresh install via Action1 — no `[CmdletBinding()]` or typed params |
| `Deploy-ZabbixAgent2-PSK-Action1.ps1` | MSI install (if missing) + PSK + config + firewall + verify (Action1-compatible) | Fresh install OR remediation via Action1 — self-contained, no pre-install needed |

### Install-ZabbixAgent2-PSK.ps1 flow

1. **Pre-flight** — assert administrator, log target info
2. **Download MSI** — fetch from `cdn.zabbix.com` using `WebClient` with TLS 1.2
3. **Install** — `msiexec /i <msi> /qn /norestart INSTALLFOLDER=... LOGFILE=...`
4. **Locate paths** — parse `Win32_Service` `PathName` to find `zabbix_agent2.exe` and config
5. **Backup config** — `zabbix_agent2.conf.backup-<timestamp>`
6. **Rewrite config** — strip managed keys, append PSK settings with UTF-8 no-BOM
7. **Write PSK file** — ASCII, no BOM
8. **Firewall** — restrict TCP 10050 inbound to Zabbix server IP (optional, `-ConfigureFirewall`)
9. **Restart service** — `Restart-Service 'Zabbix Agent 2'`
10. **Output** — service status, PSK identity + value, `Test-NetConnection`, tail of `zabbix_agent2.log`

### Defaults

| Parameter | Default | Notes |
|-----------|---------|-------|
| `-ZabbixServer` | `10.1.2.61` | NOMMA Zabbix server IP |
| `-InstallDir` | `C:\\Program Files\\Zabbix Agent 2` | Standard path |
| `-ConfigureFirewall` | off by default | Pass `-ConfigureFirewall` to enable |

## Action1 Compatibility

Action1's PowerShell execution engine does **not** support advanced function attributes. Scripts that run through Action1 must avoid:

| Construct | What Action1 does | Fix |
|-----------|------------------|-----|
| `[CmdletBinding()]` | `Unexpected attribute 'CmdletBinding'` | Remove entirely |
| Typed parameters at top level (`[string]$var`, `[int]$var`, `[switch]$var`) | `The assignment expression is not valid` | Use plain `$var = value` assignments |
| `$PSCmdlet.ShouldProcess(...)` | Unsupported in constrained context | Replace with direct execution (no `-WhatIf`/`-Confirm`) |
| Typed function params (`param([string]$Message)`) | May fail in some engine versions | Use `$args[0]` instead of a `param()` block |

### Pattern for Action1-safe scripts

```powershell
# ✅ Action1-compatible: no CmdletBinding, no typed params, no ShouldProcess
$ErrorActionPreference = 'Stop'

# Variables at top (editable in Action1 UI)
$ZabbixServer = '10.1.2.61'
$ConfigureFirewall = $true

# Helper functions using $args instead of param()
function Write-Info {
    $timestamp = Get-Date -Format 'yyyy-MM-dd HH:mm:ss'
    Write-Output "[$timestamp] $($args[0])"
}

# Use Write-Output for everything Action1 can capture
Write-Output "=== Deployment Result ==="
```

### NOMMA-SCRIPTS Action1 scripts

All three scripts in the repo follow this pattern:

- `Install-ZabbixAgent2-PSK-Action1.ps1` — full install (MSI → PSK → config → firewall → verify)
- `Deploy-ZabbixAgent2-PSK-Action1.ps1` — self-contained: installs agent if missing, then configures PSK + config + firewall + verify
- `Install-ZabbixAgent2-PSK.ps1` — same full install flow but uses `[CmdletBinding()]` and typed params for interactive PowerShell use (not Action1-compatible)

## Service pathname parsing

The Windows `Win32_Service.PathName` for Zabbix Agent 2 typically looks like:

```
"C:\Program Files\Zabbix Agent 2\zabbix_agent2.exe" --config "C:\Program Files\Zabbix Agent 2\zabbix_agent2.conf"
```

The script uses two regexes:
- `-c\s+"([^"]+)"` → captures the config path after `-c`
- `^\s*"([^"]*zabbix_agent2\.exe)"` → captures the exe path

This is more reliable than assuming the default paths, since install directory or config location may have been customized via the MSI.

## PSK vs certificate

The PSK approach is preferred for Windows endpoints because:
- No certificate lifecycle to manage (renewal, revocation)
- No CA infrastructure dependency
- No certificate stores to configure on the Windows host
- Works the same regardless of domain join status
- Lower CPU overhead for embedded devices

## Linux validation of Windows scripts

On a Linux host with `pwsh` installed:

```powershell
pwsh -NoProfile -Command '
$errors = $null
$tokens = $null
$ast = [System.Management.Automation.Language.Parser]::ParseFile(
    "/path/to/Install-ZabbixAgent2-PSK.ps1",
    [ref] $tokens, [ref] $errors
)
if ($errors) {
    $errors | ForEach-Object { Write-Host "$($_.Extent.StartLineNumber): $($_.Message)" }
    exit 1
}
Write-Host "SYNTAX OK"
'
```

Edge case: string literals containing `')` inside a `$()` subexpression cause a parse error. Assign the result to a variable first instead of inline-expanding it.