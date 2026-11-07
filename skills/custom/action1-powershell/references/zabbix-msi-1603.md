# Zabbix Agent 2 MSI Exit Code 1603 — Real-World Reproduction

## Context

Zabbix Agent 2 Windows MSI (7.4.12) failing with exit code 1603 when deployed via Action1 or run locally on a user desktop. Two distinct failure scenarios were observed in the same session.

## Scenario 1: Action1 SYSTEM context (Windows Server)

**Error output:**
```
MSI install failed with exit code 1603. Check log: C:\windows\TEMP\Install-ZabbixAgent2.log
```

**Symptom:** MSI download completes in ~1 second (suspiciously fast for a 17MB file), install fails in ~2 seconds. Script then cascades through null-reference errors.

**Root cause suspicion:** Truncated/cached download or an error page saved as `.msi`. The MSI may have been cached from a previous failed attempt, or the CDN returned a small error page.

**Fix applied:**
- MSI file size validation (reject <5MB)
- Pre-cleanup: stop service, kill stale processes, uninstall via msiexec /x
- `/lvx*` verbose logging instead of basic `LOGFILE=`

## Scenario 2: Local user desktop (not SYSTEM)

**Error output:**
```
MSI install failed with exit code 1603. Check log: C:\Users\LIAMDE~1\AppData\Local\Temp\Install-ZabbixAgent2.log
```

**Symptom:** MSI downloads correctly (passes file size check), install fails immediately. Script runs from user profile temp directory.

**Root cause suspicion:** Not running as Administrator. MSI install requires elevation, and a standard user running PowerShell without `Run as Administrator` gets exit code 1603.

**Fix applied:**
- Admin privilege check at the top of `Install-ZabbixAgent2` function
- Clear error message: "This script must run as Administrator to install Zabbix Agent 2."

## Script Changes Applied

File: `powershell/Zabbix/Deploy-ZabbixAgent2-PSK-Action1.ps1` in NOMMA-SCRIPTS repo

### Commit history

| Commit | Changes |
|--------|---------|
| `51b7deb` | Initial fix: changed `Get-ZabbixAgent2Paths` to return `$null` instead of throw, added `Install-ZabbixAgent2` function with MSI download/install |
| `cef7c81` | Added MSI file size validation, pre-cleanup (stop/kill/uninstall), `[CmdletBinding()]` with explicit `$ErrorActionPreference = 'Stop'`, log-before-throw pattern |
| `0557eb1` | Added admin privilege check, switched from `LOGFILE=` to `/lvx*` verbose logging |

## Key Lessons

1. **Always validate MSI file size** — a 1-second download of a 17MB file is a red flag. Error pages from CDN are often <10KB.
2. **Admin check is essential** — MSI install without elevation is the #1 cause of 1603 on desktop machines.
3. **`/lvx*` logging is mandatory** — the basic `LOGFILE=` parameter produces a sparse log that's useless for diagnosing 1603. `/lvx*` captures every detail.
4. **Pre-cleanup prevents cascading failures** — a previous failed install leaves the system in a state where the next install will also fail. Stop service, kill processes, uninstall via GUID.
5. **`[CmdletBinding()]` is safe inside helper functions** — Action1's restriction only applies to the top-level script `param()` block. Functions can use it freely.
6. **Log-before-throw** — in Action1, a `throw` alone may not surface the error context in stdout. Write a `Write-Info` line first.