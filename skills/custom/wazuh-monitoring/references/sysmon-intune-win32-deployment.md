# Sysmon Intune Win32 Deployment (NOMMA)

Deploy Sysmon as an Intune Win32 app so the Wazuh agent's Sysmon/Operational channel starts receiving events (Wazuh 4.14 decodes Sysmon IDs 1-26 natively; no custom decoder).

## Package contents

One folder (staff version; student version swaps `sysmon-config.xml` for the tuned config):

- `Sysmon64.exe` (from Sysinternals)
- `sysmon-config.xml` (olafhartong/sysmon-modular pre-generated **Balanced** profile; SwiftOnSecurity is outdated — last update 2024)
- `install.ps1`
- `uninstall.ps1`

Build with: `IntuneWinAppUtil -c .\Sysmon-Staff -s .\Sysmon-Staff\install.ps1 -o C:\Temp`

## install.ps1

```powershell
$ErrorActionPreference = 'Stop'
$exe = 'C:\Windows\Sysmon64.exe'
$config = Join-Path $PSScriptRoot 'sysmon-config.xml'
$sysmon = Join-Path $PSScriptRoot 'Sysmon64.exe'

if (Test-Path $exe) {
    & $exe -c $config -nologo
} else {
    & $sysmon -accepteula -i $config -nologo
}
Copy-Item $config 'C:\Windows\Sysmon-config.xml' -Force

exit $LASTEXITCODE
```

The `Copy-Item` gives a stable detection artifact — `-i <path>` remembers the config path used at install, so also copy the XML to a fixed location.

## uninstall.ps1

```powershell
$exe = 'C:\Windows\Sysmon64.exe'
if (Test-Path $exe) {
    & $exe -u force -nologo
}
exit 0
```

`-u force` kills the service and driver and removes the event channel.

## Intune app fields

| Field | Value |
|---|---|
| Install command | `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\install.ps1` |
| Uninstall command | `powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\uninstall.ps1` |
| Detection (simple) | File exists `C:\Windows\Sysmon64.exe` |
| Detection (custom PS) | service `Sysmon64` Running AND `Test-Path C:\Windows\Sysmon-config.xml` → exit 0, else exit 1 |
| Logo URL | `https://upload.wikimedia.org/wikipedia/commons/3/31/SysinternalsSuite.png` (verified 2026-10-29; 300x300 PNG, 9.8 KB) — there is no standalone Sysmon logo; Sysinternals Suite mark is the closest official |

## Description strategy (K-12)

Do NOT advertise the security system in Company Portal/Intune descriptions. Frame Sysmon as a routine maintenance utility: "Microsoft utility that keeps a running record of what programs run on this computer... helps NOMMA IT troubleshoot device problems... runs quietly in the background and needs nothing from you." No mention of monitoring, telemetry, Wazuh, or SIEM — students should not see it as a security tool.

## Rollout notes

- Agents already installed on all managed machines — the Wazuh agent MSI is NOT part of this package.
- Sysmon installs BEFORE or WITH the agent channel (no backfill — installer uses only-future-events semantics).
- Pilot 3-5 staff machines, watch ingestion volume for a week (IDs 1, 11, 3 are the volume drivers).
- Two configs as two Win32 apps: Balanced for staff, tuned (modules disabled) for students.
- Agent channel: `<localfile>` for Sysmon/Operational in the group's `agent.conf` (see `windows-client-agent-conf.md`).
