# MSI Exit Code 1603 — Zabbix Agent 2 on Windows

Exit code 1603 is msiexec's generic "fatal error during installation." It tells you *something* went wrong but rarely *what*. The root cause is almost always one of the items below — work top to bottom.

## Symptom pattern

```
MSI install failed with exit code 1603. Check log: .../Install-ZabbixAgent2.log
```

If the **log file doesn't exist at all**, msiexec failed before it could write — narrows the field to causes 1–3 below.  
If the **log file exists**, search inside for `Return Value 3`, `Error 1603`, `Disallowing installation`, or `Access denied`.

---

## 1. Not running as Administrator

`msiexec /i` requires elevation. A non-admin caller gets 1603 immediately with no log.

**Check:** `whoami` shows a non-admin account, or `[Security.Principal.WindowsPrincipal]::new([Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)` is `$false`.

**Fix:** Run PowerShell as Administrator before executing the script.

**Script guard (add to Install-ZabbixAgent2):**
```powershell
$principal = [Security.Principal.WindowsPrincipal]::new(
    [Security.Principal.WindowsIdentity]::GetCurrent()
)
if (-not $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    throw 'This script must run as Administrator to install Zabbix Agent 2.'
}
```

---

## 2. Stale registry keys from a prior install

The #1 Zabbix-specific cause. A previous install (even a failed one) left behind product registration in `HKLM\SOFTWARE\Zabbix SIA` or uninstall entries. The MSI detects a stale GUID and refuses.

**Fix — clean these keys before installing:**

```powershell
# Main Zabbix registry key
Remove-Item 'HKLM:\SOFTWARE\Zabbix SIA' -Recurse -Force -ErrorAction SilentlyContinue

# Uninstall registration
Get-ChildItem 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall' -ErrorAction SilentlyContinue |
    Where-Object { $_.GetValue('DisplayName') -like '*Zabbix*' } |
    Remove-Item -Recurse -Force -ErrorAction SilentlyContinue

# 32-bit on 64-bit
Get-ChildItem 'HKLM:\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall' -ErrorAction SilentlyContinue |
    Where-Object { $_.GetValue('DisplayName') -like '*Zabbix*' } |
    Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
```

---

## 3. Corrupted or truncated MSI download

The MSI file on disk may be incomplete — a cached error page, a truncated download, or a connection reset.

**Check — file size:** A real Zabbix Agent 2 MSI (7.4.12) is **~18.2 MB**. Anything under 5 MB is almost certainly bad.

```powershell
$msi = Get-Item 'C:\path\to\zabbix_agent2.msi'
if ($msi.Length -lt 5MB) {
    throw "Downloaded MSI is too small ($($msi.Length) bytes) — likely truncated."
}
```

**Check — CDN URL:** Always use the `-openssl` variant from `cdn.zabbix.com`:
```
https://cdn.zabbix.com/zabbix/binaries/stable/7.4/7.4.12/zabbix_agent2-7.4.12-windows-amd64-openssl.msi
```

**Fix:** Delete the stale `.msi` and re-download. In a script, always overwrite with `WebClient.DownloadFile()` (not `-OutFile` which can append).

---

## 4. OS version not supported

Zabbix Agent 2 requires **Windows 10** or **Windows Server 2016** minimum.  
**Server 2012 R2 (build 9600) is NOT supported.** The MSI may reject it with a generic 1603.

**Check:**
```powershell
$os = Get-CimInstance Win32_OperatingSystem
Write-Output "Build: $($os.BuildNumber) / Version: $($os.Version)"
```

| Build | OS | Agent 2? |
|-------|----|----------|
| < 9600 | Windows 7 / Server 2008R2 | ❌ |
| 9600 | Windows 8.1 / Server 2012R2 | ❌ (use classic agent) |
| 10240+ | Windows 10 / Server 2016+ | ✅ |

**Fix on 2012R2:** Use the classic Zabbix agent (agent 1, `zabbix_agentd.exe`) instead of Agent 2. The classic agent supports back to Windows XP / Server 2003.

---

## 5. Stale service or processes

A previous install left behind a service registration or a running process that blocks the MSI.

**Fix — clean before installing:**

```powershell
# Stop and remove service
sc.exe stop 'Zabbix Agent 2' 2>$null | Out-Null
sc.exe delete 'Zabbix Agent 2' 2>$null | Out-Null
# Also check classic agent
sc.exe stop 'Zabbix Agent' 2>$null | Out-Null
sc.exe delete 'Zabbix Agent' 2>$null | Out-Null

# Kill any running Zabbix processes
Get-Process -Name 'zabbix_agent2', 'zabbix_agentd' -ErrorAction SilentlyContinue | Stop-Process -Force

# Remove installation directories
Remove-Item 'C:\Program Files\Zabbix Agent 2' -Recurse -Force -ErrorAction SilentlyContinue
Remove-Item 'C:\Program Files\Zabbix Agent' -Recurse -Force -ErrorAction SilentlyContinue
Remove-Item "$env:ProgramData\Zabbix" -Recurse -Force -ErrorAction SilentlyContinue
```

---

## 6. SYSTEM account lacks Full Control on install folder

The Windows Installer service runs as SYSTEM. If SYSTEM doesn't have Full Control on `C:\Program Files` (or the target `INSTALLFOLDER`), the MSI fails with 1603.

**Fix:**
```powershell
icacls "C:\Program Files" /grant "SYSTEM:(OI)(CI)F" /T
```

This is rare on a standard Windows installation but can happen after security hardening or third-party permission lockdowns.

---

## 7. Windows Installer service is disabled or broken

The `msiexec` binary itself may be missing or the Windows Installer service may be stopped.

**Check:**
```powershell
Get-Service msiserver | Format-List Name, Status, StartType
```

**Fix if stopped:**
```powershell
Set-Service msiserver -StartupType Manual
Start-Service msiserver
```

---

## Diagnostic checklist

Run these in an elevated PowerShell prompt on the target machine:

```powershell
# 1. OS build
(Get-CimInstance Win32_OperatingSystem).BuildNumber

# 2. Is Zabbix already registered?
Get-ChildItem 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall' |
    Where-Object { $_.GetValue('DisplayName') -like '*Zabbix*' } |
    Select-Object PSChildName, @{N='DisplayName';E={$_.GetValue('DisplayName')}}

# 3. Is there a stale Zabbix key?
Test-Path 'HKLM:\SOFTWARE\Zabbix SIA'

# 4. MSI file size
(Get-Item "$env:TEMP\zabbix_agent2.msi").Length

# 5. Windows Installer service status
Get-Service msiserver | Format-List Name, Status, StartType
```

## Full cleanup snippet (copy-paste before retrying)

```powershell
# Run as Administrator
sc.exe stop 'Zabbix Agent 2' 2>$null
sc.exe delete 'Zabbix Agent 2' 2>$null
sc.exe stop 'Zabbix Agent' 2>$null
sc.exe delete 'Zabbix Agent' 2>$null
Get-Process zabbix_agent2, zabbix_agentd -ErrorAction SilentlyContinue | Stop-Process -Force

Remove-Item 'HKLM:\SOFTWARE\Zabbix SIA' -Recurse -Force -ErrorAction SilentlyContinue
Get-ChildItem 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall' -ErrorAction SilentlyContinue |
    Where-Object { $_.GetValue('DisplayName') -like '*Zabbix*' } |
    Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
Get-ChildItem 'HKLM:\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall' -ErrorAction SilentlyContinue |
    Where-Object { $_.GetValue('DisplayName') -like '*Zabbix*' } |
    Remove-Item -Recurse -Force -ErrorAction SilentlyContinue

Remove-Item 'C:\Program Files\Zabbix Agent 2' -Recurse -Force -ErrorAction SilentlyContinue
Remove-Item 'C:\Program Files\Zabbix Agent' -Recurse -Force -ErrorAction SilentlyContinue
Remove-Item "$env:ProgramData\Zabbix" -Recurse -Force -ErrorAction SilentlyContinue

Write-Output "Cleanup complete. Ready to retry MSI install."
```

## Verbose MSI logging

Always use `/lvx*` (not `LOGFILE=`) for diagnostic logging:

```powershell
# ✅ Verbose + extra debugging + flush immediately
'/lvx*', "C:\path\install.log"

# 🟡 Basic only (missing detail for 1603 diagnosis)
"LOGFILE=C:\path\install.log"
```

In the verbose log, search for these strings:
- `Return Value 3` — msiexec returned 1603
- `Disallowing installation` — MSI detects it's already installed
- `Cannot access file` — Permission issue
- `Access denied` — Permission issue
- `Product: Zabbix Agent` — Look for rollback/revert messages