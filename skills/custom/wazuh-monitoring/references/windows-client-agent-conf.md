# Windows 11 Client Agent Configuration (Staff/Student)

Design for two Wazuh agent groups on a single Wazuh 4.14 manager (Debian 13).
Applies to Entra/Intune-managed Windows 11 laptops, 50–200 endpoints.

## Design Principles

| Group | Approach |
|-------|----------|
| **STAFF** | Full fidelity: unfiltered Security, Sysmon (SwiftOnSecurity full config), PowerShell Operational, all six channels |
| **STUDENT** | Noise-tuned: Security XPATH-filtered to 14 event IDs, Sysmon with a restricted config (IDs 1,3,7,11,13,23,25 only), no PowerShell channel (Intune remediation scripts spam 4104), reduced FIM limits |

One `<localfile>` per channel per `<agent_config>` block — `<log_format>`/`<location>` are children of `<localfile>`, never siblings.

## Channel Selection

| Channel | Staff | Student | Est. vol/day/endpt | Detects |
|---------|-------|---------|--------------------|---------|
| Security | full | XPATH-filtered | 500–15k | Logons, 4688+cmd, scheduled tasks, audit tamper, account changes |
| Application | yes | yes | 200–1.5k | MSI installs (your original install-detection goal), crashes |
| System | yes | yes | 100–800 | Service installs (7045 — top persistence signal), USB drivers |
| Defender/Op | yes | yes | 50–500 | 1116/1117 malware, 5001/5007 tampering |
| Sysmon | full SwiftOnSecurity modular | tuned: IDs 1,3,7,11,13,23,25 | 1k–50k | Process trees+hashes, Run keys, file drops, hollowing |
| PowerShell/Op | yes (4104) | no initially | 200–2k | Encoded cmd, AMSI bypass, IEX |
| Firewall | skip | skip | very high | 5156 flood doubles manager load — not worth it on laptops |

Volume estimates are from community experience (SwiftOnSecurity, Wazuh forum). **Pilot 3–5 machines per group before fleet-wide rollout.**

## XPATH Security Filter (for Students)

Reduces Security ingest ~60-80% by dropping high-volume low-signal events (5156, 5145, 4672, 4663, 4674). Applied in the `<localfile>` block's `<query>` tag:

```xml
<localfile>
  <location>Security</location>
  <log_format>eventchannel</log_format>
  <only-future-events>yes</only-future-events>
  <reconnect_time>10s</reconnect_time>
  <query>Event[System[(EventID = 4688 or EventID = 4698 or EventID = 4699 or EventID = 4700 or EventID = 4624 or EventID = 4625 or EventID = 4720 or EventID = 4726 or EventID = 4728 or EventID = 4732 or EventID = 1102 or EventID = 4697 or EventID = 4673 or EventID = 4719)]]</query>
</localfile>
```

- **XPATH filter must exclude flood-risk EIDs on student endpoints.** EventIDs 4624 (logon success) and 4688 (process creation) are the two highest-volume Security events — both can flood the manager when XPATH-filtered but not excluded. For noise-tuned Student groups, the filtered set should omit both:

```xml
<query>Event/System[(EventID = 1102) or (EventID = 4719) or (EventID = 4720) or (EventID = 4722) or (EventID = 4725) or (EventID = 4728) or (EventID = 4732) or (EventID = 4739) or (EventID = 4740) or (EventID = 4625) or (EventID = 4698) or (EventID = 4699) or (EventID = 4697)]</query>
```

14 IDs from the Staff full set is for Staff; for Student tuned, remove 4688 and 4624 to reduce ~60% ingest. The parenthesized form is valid and improves readability.

## Sysmon ID Tuning

Wazuh decodes Sysmon IDs 1–26 natively (ruleset `0595-win-sysmon_rules.xml`, groups 61603–61654). Deeper child rules exist for IDs 1 (0800), 3 (0810), 7 (0820), 11 (0830), 13 (0860), 8 (0870), 20 (0950), 10 (0945). IDs 16–18, 24, 26 have thin/no child-rule coverage — confirm on your manager (`less /var/ossec/ruleset/rules/0595-win-sysmon_rules.xml`) before trusting them.

**Student-tuned subset:** 1 (process create), 3 (network connect), 7 (DLL load), 11 (file create), 13 (registry Run key), 23 (file delete), 25 (process hollowing). These hit the highest-signal detection areas without flood-level noise.

Deploy two Sysmon configs as separate Intune Win32 apps — SwiftOnSecurity sysmon-modular full export for staff, a generator-selected subset for students.

## Prerequisites (check before deploy)

### 1. Audit Policy — Intune Settings Catalog
Devices → Configuration → Settings Catalog:
- *Audit Process Creation* = Enabled
- *Include command line in process creation events* = Enabled (without this, 4688 has no command line)
- *Audit Logon* (Success+Failure), *Audit Other Logon/Logoff Events* (for 4698/4699/4700), *Audit Security System Extension* (for 4697), *Audit Policy Change* + *Audit Security State Change* (for 4719, 1102)

**Verify:**
```powershell
Get-WinEvent -FilterHashtable @{LogName='Security';Id=4688} -MaxEvents 1 | fl
# Must show ProcessCommandLine populated
auditpol /get /category:*
```

### 2. PowerShell Logging — Check First
```powershell
# Script block logging (5.1 + 7+)
Get-ItemProperty 'HKLM:\SOFTWARE\Policies\Microsoft\Windows\PowerShell\ScriptBlockLogging' -ErrorAction SilentlyContinue
Get-ItemProperty 'HKLM:\SOFTWARE\Policies\Microsoft\PowerShellCore\ScriptBlockLogging' -ErrorAction SilentlyContinue
# Confirm 4104 events flowing
Get-WinEvent -LogName 'Microsoft-Windows-PowerShell/Operational' -MaxEvents 5 | Where-Object Id -eq 4104
```
`$null` = off. Enable via Settings Catalog: *Turn on PowerShell Script Block Logging* = Enabled (do NOT enable invocation start/stop 4105/4106 — too noisy), *Turn on Module Logging* with `Microsoft.PowerShell*`.

Set both `HKLM\SOFTWARE\Policies\Microsoft\Windows\PowerShell\` and `HKLM\SOFTWARE\Policies\Microsoft\PowerShellCore\` if PW7 is installed.

**Default PowerShell channel is 15 MB and rotates fast** — accept or set via remediation script.

### 3. Sysmon Deployment via Intune
Win32 app package: `Sysmon64.exe` + config XML + `install.cmd`. Config source:
- **Staff:** Olaf Hartong sysmon-modular (https://github.com/olafhartong/sysmon-modular) — Balanced pre-generated release profile (`sysmonconfig-export.xml` in the repo root); SwiftOnSecurity sysmon-config is its stale foundation (last push 2024-07), not the same repo
- **Student:** same repo's generator, disable modules for IDs 2,5,6,8,9,10,12,14,15,19,20,22,24

**The Sysmon Win32 app is independent of the Wazuh agent.** Do NOT bundle the Wazuh MSI — agents are already deployed fleet-wide; the Sysmon package only reaches Wazuh through the group `agent.conf` channel entry (section below). No backfill: install Sysmon before or with the channel (`only-future-events`).

**install.cmd** — branch on already-installed Sysmon; Sysmon installs itself to `C:\Windows\Sysmon64.exe`, and re-running `-i` on an existing install fails/duplicates:
```cmd
@echo off
if exist "C:\Windows\Sysmon64.exe" (
  "C:\Windows\Sysmon64.exe" -c "%~dp0sysmon-config.xml" --nologo
) else (
  "%~dp0Sysmon64.exe" -accepteula -i "%~dp0sysmon-config.xml" --nologo
)
exit /b %ERRORLEVEL%
```

**Wrap and upload** (IntuneWinAppUtil runs on a Windows box):
```powershell
.\IntuneWinAppUtil.exe -c .\Sysmon-Staff -s .\Sysmon-Staff\install.cmd -o C:\Temp
```

**Intune app fields** (Apps → Windows → Add → Windows app (Win32)):
- Install command: `install.cmd`; Install behavior: **System**; Device restart: No restart
- Detection rule: File exists `C:\Windows\Sysmon64.exe` (`-c` update path keeps detection true after config refresh)
- Logo: PNG, <1 MB, no transparency. No standalone Sysmon logo exists — use the Sysinternals Suite mark, direct Commons URL verified HTTP 200 PNG 300×300: `https://upload.wikimedia.org/wikipedia/commons/3/31/SysinternalsSuite.png`. To re-verify or find images: query `https://commons.wikimedia.org/w/api.php?action=query&titles=File:NAME&prop=imageinfo&iiprop=url|size&format=json` — simple-icons does NOT ship a sysinternals icon (404).
- Assign: Staff device group, Required. Repeat package for Student with tuned config.

Deploy order: pilot 3-5 staff first with sysmon-modular default, measure Sysmon volume for a week (`rule.groups: sysmon`), tune the Sysmon XML (not agent.conf), then roll fleet-wide.

### 4. Agent Group Assignment
```bash
# Create groups
/var/ossec/bin/agent_groups -a -g staff -i <agent-id>
/var/ossec/bin/agent_groups -a -g student -i <agent-id>
# Force merged.mg regeneration after editing agent.conf
/var/ossec/bin/agent_groups -s && systemctl restart wazuh-manager
```

## Anti-Tampering (Defender over Wazuh)

**Wazuh's `<wazuh_config><anti_tampering>` element was removed from current Windows agent docs** (4.14.x). The feature exists only as Linux `package_uninstallation` protection. Do NOT include `<anti_tampering>` in a Windows group's agent.conf unless you have tested that your specific agent build accepts it — watch ossec.log for `Invalid element` warnings.

On Windows endpoints, use Defender Tamper Protection (set via Intune Attack Surface Reduction policy) instead. It prevents non-admin users from disabling Defender AV — and by extension an agent with Filebeat/eventchannel collection is harder to kill.

## Buffer Protection

Add a `<client_buffer>` block to every Windows group to survive bursty eventchannel volumes:

```xml
<client_buffer>
  <disabled>no</disabled>
  <queue_size>10000</queue_size>
</client_buffer>
```

- `queue_size` is **event count**, not bytes (range 1–100000, default 5000).
- 4104 script-block events + Sysmon 1/11 during lab periods can exceed the 5000 default.
- Test one week with 10000; raise to 20000 only if `ossec.log` shows buffer-dropped events.

## FIM / Syscheck for Attacker-Used Directories

Beyond the critical-system paths shown above, monitor attacker-used staging and persistence paths with `realtime="yes"` and a `restrict` attribute to executable extensions:

```xml
<directories realtime="yes" restrict="\.exe$|\.dll$|\.ps1$|\.bat$|\.cmd$|\.vbs$|\.js$|\.wsf$|\.scr$|\.pif$|\.com$|\.hta$|\.lnk$">C:\Windows\Temp</directories>
<directories realtime="yes" restrict="\.exe$|\.dll$|\.ps1$|\.bat$|\.cmd$|\.vbs$|\.js$|\.wsf$|\.scr$|\.pif$|\.com$|\.hta$">C:\Users\*\AppData\Local\Temp</directories>
```

**Agent version constraint:** `C:\Users\*` wildcards require agent >= 4.6. Older agents silently ignore wildcards — use explicit paths for pre-4.6 agents.

**Restrict attribute:** Lengthy restrict patterns with 14+ extensions are valid and practical — Wazuh applies the regex before generating FIM events, so Temp dirs are checked for executables only, not every `.log` or `.txt` write.

## Registry Run/RunOnce Keys

Use `arch="both"` to cover both 64-bit and 32-bit (Wow6432Node) application autostart paths:

```xml
<windows_registry arch="both">HKEY_LOCAL_MACHINE\Software\Microsoft\Windows\CurrentVersion\Run</windows_registry>
<windows_registry arch="both">HKEY_LOCAL_MACHINE\Software\Microsoft\Windows\CurrentVersion\RunOnce</windows_registry>
```

The default arch is `32bit` only — without `arch="both"` 64-bit Run key entries are invisible.

## SCA

Enable the stock CIS Windows benchmark. The `<sca>` element uses `<enabled>yes</enabled>`, NOT `<disabled>no</disabled>` (the latter produces warning 1230). No `<policies>` block needed unless replacing the built-in:

```xml
<sca>
  <enabled>yes</enabled>
  <scan_on_start>yes</scan_on_start>
  <interval>12h</interval>
  <skip_on_error>yes</skip_on_error>
</sca>
```

## Phased Deployment (recovery from deleted group config)

When rebuilding a deleted agent.conf for Windows client group, deploy in tiers:

- **Tier 0 (immediate):** Sysmon channel + Defender filtered to detection/tamper EIDs + PowerShell 4104 + client_buffer 10000. These four restore the mandatory sources.
- **Tier 1 (a few days later):** Filtered Security channel (omit 4688/4624) + FIM on Startup dirs + Registry Run keys + SCA.
- **Tier 2 (later):** RDP RemoteConnectionManager channel + System/Application at Level≤3 + Scheduled-tasks FIM — added one at a time on a pilot group.
- **Explicitly skip:** full unfiltered Security or Sysmon (alert fatigue), whodata FIM (fragile across Windows updates), report_changes on Temp dirs (disk-bloat for near-zero benefit), and Windows `<anti_tampering>` (removed from current docs).

## Volume Expectations (200-endpoint fleet)

| Metric | Staff (full) | Student (tuned) |
|--------|-------------|-----------------|
| Events/day/endpoint | ~15k–70k | ~2k–10k |
| Alerts (≥3)/day/endpoint | ~200–800 initially (→~100 tuned) | ~20–100 |
| Manager load driver | Sysmon 1+11+3 (sysmon-modular defaults) | XPATH-filtered Security |

**Load levers (in order of effectiveness):** XPATH filters first (cheapest — cuts at agent before wire), indexer retention/disk, `<log_alert_level>` in manager alerts config. Don't reduce channels until XPATH tuning is exhausted — you can't recover events you never collected.

## Files

Two `agent.conf` files, one per group at `/var/ossec/etc/shared/<group>/agent.conf`. See the conversation in session history (2026-09-17) for the full XML blocks and the `<localfile>` wrapper pattern.