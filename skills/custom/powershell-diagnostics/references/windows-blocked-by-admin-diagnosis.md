# "Blocked by Admin" Error Diagnosis

## Overview

When a Windows user sees *"This app has been blocked by your system administrator"* (or the red UAC prompt *"An administrator has blocked you from running this app"*), the root cause is **not necessarily AppLocker**. In K-12 and enterprise environments where teachers/staff run as standard users, the most common cause is **UAC denying elevation to a standard user** — the installer requires admin rights and the user has none.

## Diagnostic Flow

Run these checks in order. Stop when you have a definitive cause.

### 1. Is AppLocker active?

```powershell
# Check service
$svc = Get-CimInstance -ClassName Win32_Service -Filter "Name='AppIDSvc'"
"AppLocker Service: $($svc.State) (Startup: $($svc.StartMode))"

# Check for any AppLocker policy
$srp = Get-ItemProperty -Path 'HKLM:\Software\Policies\Microsoft\Windows\SrpV2' -ErrorAction SilentlyContinue
"AppLocker Policy RegKey Exists: $($null -ne $srp)"
```

**AppLocker is not the cause when:**
- `AppIDSvc` is Stopped (or not running)
- No `SrpV2` registry key exists under `HKLM\Software\Policies\Microsoft\Windows`
- No AppLocker block events in Event Log (`Applications and Services Logs/Microsoft/Windows/AppLocker/MSI and Script`)

### 2. Is Smart App Control active? (Windows 11 only)

```powershell
$sac = Get-CimInstance -Namespace 'Root\Microsoft\Windows\CI' -ClassName 'MSFT_CI' -ErrorAction SilentlyContinue
"Smart App Control: $($sac.SmartAppControlState)"
```

Values: `0`=Off, `1`=Evaluation, `2`=Enforcement. Smart App Control only exists on Windows 11 — on Windows 10 this check returns nothing.

### 3. Is Defender ASR blocking execution?

```powershell
# Check recent ASR blocks (last 24 hours)
$events = Get-WinEvent -FilterHashtable @{
    LogName   = 'Microsoft-Windows-Windows Defender/Operational'
    ID        = 1121
    StartTime = (Get-Date).AddHours(-24)
} -ErrorAction SilentlyContinue
"Defender ASR Blocks (24h): $($events.Count)"
```

### 4. Is Code Integrity (Device Guard / HVCI) blocking?

```powershell
$ciEvents = Get-WinEvent -FilterHashtable @{
    LogName   = 'Microsoft-Windows-CodeIntegrity/Operational'
    ID        = 3076
    StartTime = (Get-Date).AddHours(-24)
} -ErrorAction SilentlyContinue
"Code Integrity Blocks (24h): $($ciEvents.Count)"
```

### 5. Is the user a standard user trying to run an installer?

This is the **most likely cause** when checks 1-4 are clean.

```powershell
$user = Get-CimInstance -ClassName Win32_ComputerSystem
$isAdmin = ([Security.Principal.WindowsPrincipal]::new(
    [Security.Principal.WindowsIdentity]::GetCurrent()
)).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

"Console User: $($user.UserName)"
"Script Running As Admin: $isAdmin"

# Check what the user was trying to run
# (Look for recent Process Creation events for setup/installer names)
$setupEvents = Get-WinEvent -FilterHashtable @{
    LogName   = 'Security'
    ID        = 4688
    StartTime = (Get-Date).AddHours(-4)
} -ErrorAction SilentlyContinue | Where-Object {
    $_.Properties[5].Value -match '\.(exe|msi)$'
} | Select-Object TimeCreated, @{n='Process';e={$_.Properties[5].Value}}
$setupEvents | Format-Table -AutoSize
```

## Root Cause Explanation

**Standard User + Elevation-Required Installer = "Blocked by Admin"**

Windows UAC's `ConsentPromptBehaviorUser` registry value controls what happens when a standard user attempts to run a binary that requires elevation. The default behavior (value `0`) is: **automatically deny the elevation request and display the "blocked by admin" message.**

This is NOT AppLocker. The message text is identical, but the mechanism is different:

| Mechanism | Admin Message | Non-Admin Message |
|-----------|--------------|-------------------|
| UAC elevation deny | *"An administrator has blocked you from running this app"* | Same (confusingly) |
| AppLocker block | *"This app has been blocked by your system administrator"* | Same |

## The Fix

**Do NOT disable UAC or change `ConsentPromptBehaviorUser`** — that would let standard users elevate without credentials.

Instead, deploy the software as SYSTEM via a management tool (Action1, PDQ, SCCM, Intune):

```
# Silent install as SYSTEM (Action1, PDQ Deploy, etc.)
# The installer runs as SYSTEM with full admin rights — no UAC prompt at all.
Installer.exe /S
```

Or deploy the installer's per-machine scope via Intune/Group Policy:
```
# MSI deployed via GPO or Intune
msiexec /i "Installer.msi" /qn /norestart ALLUSERS=1
```

## Summary Decision Table

| AppIDSvc State | SrpV2 RegKey | User is Standard? | Likely Cause |
|----------------|-------------|-------------------|-------------|
| Stopped | Absent | Yes | **UAC elevation deny** — deploy as SYSTEM |
| Running | Present | Yes | **AppLocker policy** — check specific rules |
| Running | Present | No (admin) | **AppLocker policy** — check MSI/script rules |
| Stopped | Absent | No (admin) | Run installer directly (should work) |

## Pitfalls

1. **The error message is identical for UAC and AppLocker** — never diagnose from message text alone. Always check the mechanism.
2. **AppLocker can be active even when AppIDSvc shows Stopped** if the last policy applied cached rules. Always also check the `SrpV2` registry key and Event Log block events.
3. **Smart App Control only exists on Windows 11** — on Windows 10 it's not present at all. Don't report it as "off" on Win10; report "not applicable".
4. **Standard user + browser download** — a teacher downloading an installer from a browser and double-clicking it triggers UAC elevation deny. The browser may also add a Mark-of-the-Web warning, but the "blocked by admin" is UAC, not MOTW.
5. **Do not lower UAC settings** to fix this. UAC is a security boundary between standard users and admin rights. Deploy as SYSTEM instead.
