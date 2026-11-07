---
name: action1-powershell
description: "Convert standard PowerShell scripts to Action1-compatible format — Action1's PS engine rejects `[CmdletBinding()]`, typed parameters, and `$PSCmdlet.ShouldProcess()`. Covers the conversion rules and a verification checklist."
version: 1.2.0
author: Hermes (orchestrator)
license: MIT
metadata:
  hermes:
    tags: [powershell, action1, windows, deployment, scripting]
    related_skills: []
---

# Action1-Compatible PowerShell Scripts

## Overview

Action1 runs PowerShell scripts in a constrained execution context that rejects advanced PowerShell features. These scripts must avoid certain constructs. This skill covers the conversion rules and a verification checklist.

## When to Use

- A user reports that a `.ps1` script fails in Action1 with "Unexpected attribute 'CmdletBinding'" or parser errors on `param()`
- You're creating a new script specifically for Action1 deployment
- You're porting an existing script from interactive use to Action1

### Deliverable format

When you deliver an Action1-compatible script, include:
- **Script name** — short, descriptive, what it does (e.g., "Hyper-V Rolling Checkpoints (Keep Last 6)")
- **Description** — one or two sentences covering what the script does, what it affects, and any non-obvious behavior
- **Parameters** — what the user puts in Action1's Parameters field as a single string (e.g., "VM1,VM2,VM3 — comma separated")

The user creates a script in Action1 with the given name and description, pastes the code, and sets parameters as instructed.

## Scope Boundary: Action1 vs. Standard PowerShell 7

Apply these restrictions **only** when the target is Action1's constrained script runner. A normal PowerShell 7 script should retain idiomatic advanced scripting features such as `[CmdletBinding()]`, typed parameters, structured `param()` blocks, `ShouldProcess`, and `Write-Host` when those features improve safety or operator experience. Do not strip a standard PowerShell 7 diagnostic script down to Action1 syntax merely because both files use `.ps1`.

For standard PowerShell 7 Microsoft Graph diagnostics, prefer:

- typed parameters with validation and safe defaults;
- explicit read-only authentication scopes;
- a GET-only Graph request wrapper;
- per-check error capture that reports `UNKNOWN` rather than treating unavailable data as `FALSE`;
- timestamped JSON artifacts and parser/static validation.

This distinction prevents the Action1 compatibility checklist from degrading a full diagnostic or audit script.

## Conversion Rules

Take a script that works in interactive PowerShell and strip it down for Action1:

### 1. Remove `[CmdletBinding()]`
```powershell
# ❌ Interactive
[CmdletBinding(SupportsShouldProcess = $true, ConfirmImpact = 'Medium')]
param(
    [string]$ZabbixServer = '10.1.2.61',
    [switch]$ConfigureFirewall
)

# ✅ Action1
$ZabbixServer = '10.1.2.61'
$ConfigureFirewall = $true
```

### 2. Remove ALL typed parameters
- `[string]`, `[int]`, `[switch]`, `[bool]` — all rejected
- Use plain `$var = value` assignments at the top of the script (the editable section)
- Comment each variable clearly so the user knows what to tweak

### 3. Remove the top-level `param()` block entirely
- Action1 rejects `param()` at script level in its constrained mode
- Replace all parameters with script-scoped variables

### 4. Remove `$PSCmdlet.ShouldProcess(...)` calls
- These are tied to `[CmdletBinding()]` and `-WhatIf`/`-Confirm`
- Execute operations directly with no WhatIf guard
- The user can test by running the script on a single machine first

### 5. Remove `-WhatIf` and `-Confirm` support
- Action1 scripts run and apply changes — no dry-run mode
- Document destructive operations in comments instead

### 6. Use `$args[0]` in helper functions instead of `param()`
```powershell
# ❌ Interactive
function Write-Info {
    param([string]$Message)
    Write-Host "[$(Get-Date -Format 'HH:mm:ss')] $Message"
}

# ✅ Action1
function Write-Info {
    Write-Output "[$(Get-Date -Format 'HH:mm:ss')] $($args[0])"
}
```

### 6b. Pass a list as a comma-separated string parameter

Action1's "Parameters" field passes its contents as a single string to `$args[0]` (prefixed with a space). Action1 has no array parameter type — you cannot pass `$args[0]`, `$args[1]`, etc. for multiple parameters. To pass a list of items, use a single comma-separated string and split in the script:

```powershell
# Action1 Parameters field:  NOMMA-DOCKER,NOMMA-Papercut,NOMMA-Snipe-IT,NOMMA-Wazuh,NOMMA-Zabbix

$VmArg = $args[0]
if (-not $VmArg) {
    Write-Output "FAILED: no VM list passed. Pass comma-separated names: VM1,VM2,VM3"
    exit 1
}
$Vms = $VmArg -split '\s*,\s*' | Where-Object { $_ }
# $Vms = @('NOMMA-DOCKER', 'NOMMA-Papercut', ...)
```

Always trim and filter empty entries after splitting — Action1's trailing/leading whitespace is unpredictable.

#### Named-arg fallback pattern (for scheduled scripts)

For scheduled (non-interactive) scripts, the "exit on missing" pattern breaks the automation if Action1's Parameters field is misconfigured or empty. Instead, accept both the `-Name value` and bare `value` forms, with a hardcoded default:

```powershell
$DefaultVms = 'VM-NAME';
$VmArg = (($args -join ' ') -replace '^-Vms\s*', '' -replace '^-Vms$', '').Trim();
if (-not $VmArg) { $VmArg = $DefaultVms };
$Vms = $VmArg -split '\s*,\s*' | Where-Object { $_ };
```

This handles all Action1 invocation scenarios without failing:

| Action1 Parameters field | Result |
|---|---|
| *(empty)* | Defaults to `$DefaultVms` |
| `-Vms A,B` | Strips `-Vms` prefix, splits to array |
| `A,B` | Bare CSV, direct split |
| `-Vms` (no value) | Falls back to default |

### 7. Use `[Console]::Out.WriteLine` for logging inside functions; `Write-Output` only for final script output

**This is the most common Action1 bug.** `Write-Output` sends data to the **success pipeline** — the same channel a function uses to return its result. If a function calls `Write-Output` for logging and also returns a value, the caller captures both mixed together.

**Action1 also captures `Write-Host`** into the captured script output stream. This means `Write-Host` also pollutes the return value.

**The correct pattern:**

```powershell
# ❌ Broken: Write-Output logging pollutes the return value
function Get-AgentRoot {
    $service = Get-CimInstance Win32_Service -Filter "Name='Zabbix Agent 2'"
    $root = ($service.PathName -match 'C:\\\\Program Files.*?(?=\\\\zabbix_agent2\.exe)' ? $matches[0] : "")
    Write-Output "Agent root: $root"        # ← GOES TO PIPELINE, captured by caller
    return $root
}
$root = Get-AgentRoot   # $root = "@('Agent root: C:\...', 'C:\...')" — TWO values!
Join-Path $root "scripts"  # ← FAILS: "Cannot find drive. A drive with the name 'Agent root: C:\...'"

# ❌ Also broken: Write-Host also pollutes (Action1 captures it)
function Get-AgentRoot {
    ...
    Write-Host "Agent root: $root"
    return $root
}
# Action1 captures Write-Host output into the pipeline — same bug

# ✅ Correct: [Console]::Out.WriteLine bypasses the pipeline entirely
function Get-AgentRoot {
    $service = Get-CimInstance Win32_Service -Filter "Name='Zabbix Agent 2'"
    $root = ($service.PathName -match 'C:\\\\Program Files.*?(?=\\\\zabbix_agent2\.exe)' ? $matches[0] : "")
    [Console]::Out.WriteLine("Agent root: $root")   # ← goes to stdout, NOT the pipeline
    return $root
}
$root = Get-AgentRoot   # $root = "C:\..." — one value, clean
Join-Path $root "scripts"  # ← works
```

When to use each:

| Output method | Goes to pipeline? | Captured by Action1? | Use for |
|---|---|---|---|
| `Write-Output` | YES | YES | **Final script output only** (the single value the script is meant to produce) |
| `Write-Host` | YES (in Action1) | YES | **Avoid entirely** — Action1 captures it into the pipeline |
| `[Console]::Out.WriteLine` | NO | YES | **Logging inside functions** that return a value to the caller |

**Rule of thumb:** If a function has a `return` statement, every logging call inside it must use `[Console]::Out.WriteLine`, not `Write-Output` or `Write-Host`. The only exception is a top-level helper that never needs its return value captured (e.g. a `Write-Info` wrapper that prints and returns nothing).

### 7b. String parameter coercion: Action1 has no Switch type

Action1 passes all parameters as strings. When your script is run with `-Force True`, `True` is a string, not a `[switch]` — and if your first parameter is `[string]$AgentRoot`, the string `"True"` binds positionally to `$AgentRoot`.

```powershell
# ❌ Broken: Action1 passes -Force as string "True"
param(
    [string]$AgentRoot = "",
    [switch]$Force        # ← Action1 cannot create a SwitchParameter
)
$Force = $true            # ← $Force is still "True" (string), not $true (bool)

# ✅ Correct: plain variables with string coercion
$AgentRoot = ""
$Force = $false
$SkipRestart = $false

# Coerce Action1-style string parameters
if ($Force -is [string]) { $Force = ($Force -match '^(?i:true|1|yes)$') }
if ($SkipRestart -is [string]) { $SkipRestart = ($SkipRestart -match '^(?i:true|1|yes)$') }
```

### 7c. Self-test stderr under $ErrorActionPreference = "Stop"

When a self-test does `2>&1` to capture stderr, `$ErrorActionPreference = "Stop"` turns any stderr line into a **terminating error** (NativeCommandError), aborting the self-test. Relax EAP around the native call:

```powershell
$prevEAP = $ErrorActionPreference
$ErrorActionPreference = "Continue"
try {
    $output = & powershell.exe -NoProfile -File $scriptPath -Mode discover 2>&1
}
finally {
    $ErrorActionPreference = $prevEAP
}
# Judge failure from $LASTEXITCODE, not from whether a throw happened
```

### 7d. PS 5.1 console-width corruption on long output

When no console is attached (Action1 headless), `Write-Output` wraps strings at 120 characters. This **corrupts** long output like Zabbix LLD JSON mid-token:

```powershell
# ❌ Broken: Write-Output wraps at 120 chars on a pipe
Write-Output ('[' + ($rows -join ',') + ']')   # ← 400-char JSON gets line-wrapped

# ✅ Correct: [Console]::Out.WriteLine is width-independent
[Console]::Out.WriteLine('[' + ($rows -join ',') + ']')
```

Always use `[Console]::Out.WriteLine` for any output that must be byte-identical (JSON, structured data, discovery payloads). Reserve `Write-Output` for human-readable final status lines.

### 8. Generate unique values at runtime (don't hardcode)
```powershell
# ❌ Hardcoded PSK
$PskValue = 'E6972D51CA9309DB0DA03CECE7ACC56A2878E13C6BB980BB01AD8BB767E88CD2'

# ✅ Random PSK per endpoint
$randomBytes = New-Object byte[] 32
$rng = New-Object System.Security.Cryptography.RNGCryptoServiceProvider
$rng.GetBytes($randomBytes)
$rng.Dispose()
$PskValue = [BitConverter]::ToString($randomBytes) -replace '-', ''
```

### 9. Line-collapse resilience (Action1 script runner mangling)

Action1's script runner may collapse or mangle line structure when passing the script to the PowerShell engine — newlines become spaces, and comment lines can merge with adjacent code lines. This breaks scripts that parse fine in interactive PowerShell.

**Known failure modes:**

- `if`/`elseif` chains: if a comment line merges into the `if` line, the entire `if` block becomes a comment and `elseif` becomes a standalone command — triggering `"elseif is not recognized"`.
- Consecutive statements without `;` separators: collapsed lines like `$Keep = 6 $DefaultVms = 'value'` produce a parse error.
- Multiline pipelines: a pipeline split across lines can land at an invalid position when collapsed.
- Comments above code lines: a comment followed by a code statement on the next line merges into one line → the comment consumes the code.

**Resilience rules:**

1. **Remove all comments** from the script body. The description goes in Action1's Name/Description fields, not in the code.
2. **Use `if {} else {}` instead of `if {} elseif {}`** — binary choice only. For three+ branches, use `switch` or nested `if/else`.
3. **Terminate every statement with `;`** — semicolons act as statement separators when newlines are removed.
4. **Keep pipelines on a single line** — do not split a pipeline across lines inside code blocks.

**Validation — test your script against all three mangling modes before shipping:**

```powershell
$src = Get-Content script.ps1
$shapes = @{
    'normal'   = $src -join "`n"
    'one-line' = $src -join ' '
    'concat'   = $src -join ''
}
foreach ($k in $shapes.Keys) {
    $errs = $null
    $null = [System.Management.Automation.Language.Parser]::ParseInput($shapes[$k], [ref]$null, [ref]$errs)
    if ($errs.Count) { throw "${k}: parse failed: $($errs[0].Message)" }
}
```

Also validate argument handling via real command-line test: invoke with `pwsh -File script.ps1` for each arg scenario the user will use.

### 10. Forensic data-collection scripts (info-only, no changes)

Action1 is the user's preferred tool for getting endpoint forensic data (file hashes, signatures, file version info) when triaging Wazuh alerts. Unlike deploy scripts, these are read-only info collection — they output structured data for the user to review.

**Output format:** Use pipe-delimited `KEY|VALUE` lines. This is human-readable in Action1's script output and easy for the user to scan for the specific field they need (SHA256, signer, etc.) without parsing JSON:

```
PATH|C:\Program Files\...\Shell.exe
SHA256|A1B2C3...
SIGNER|CN=FastTrack Software ApS...
SIGNATURE_STATUS|Valid
FILE_VERSION|1.2.3.4
RESULT|OK
```

**Key design rules for forensic scripts:**

1. **No change-apply logic** — these scripts never modify, install, or run the target file. They read file metadata only.
2. **`-ErrorAction SilentlyContinue` on every operation** — the file may be locked, gone, or inaccessible. Missing data is better than a crashing script. Output `UNSIGNED` / `NOT_FOUND` explicitly.
3. **Default path, overridable via Parameters field** — the script has a hardcoded default ($TargetPath) that covers the most common check. The user pastes a different path into Action1's Parameters field to override it. Parse `$args[0]` and skip override if empty or too short (avoid picking up the default space prefix).
4. **RESULT|OK at the end** — a final status line lets the user confirm the script ran completely. If a critical section fails (file not found), exit 1 after outputting `RESULT|FAILED|reason`.
5. **Pipe-delimited, not JSON** — Action1's output viewer wraps JSON and the user would need to parse it. `KEY|VALUE` lines are scanable and copyable.
6. **Write-Output only for the final structured output** — use `[Console]::Out.WriteLine` for any logging that shouldn't be captured, but for forensic scripts the output IS the result, so Write-Output the KEY|VALUE lines is correct.

**Common operations to build into forensic scripts:**

| Operation | Code |
|-----------|------|
| File hash (SHA256) | `(Get-FileHash -LiteralPath $TargetPath -Algorithm SHA256).Hash` |
| Authenticode signature | `Get-AuthenticodeSignature -LiteralPath $TargetPath` |
| File version info | `(Get-Item -LiteralPath $TargetPath).VersionInfo` |
| File size | `(Get-Item -LiteralPath $TargetPath).Length` |
| Digital signer subject | `$sig.SignerCertificate.Subject` |
| Certificate validity | `$sig.SignerCertificate.NotBefore/NotAfter` |
| Certificate issuer | `$sig.SignerCertificate.Issuer` |

**When the user asks for a forensic check that doesn't have an existing script, build one from the pattern above, add it as `scripts/<name>-action1.ps1` to the `wazuh-monitoring` skill, then reference it in the triage response.**

## Verification Checklist

After converting, verify no Action1-incompatible constructs remain:

```bash
grep -n 'CmdletBinding\|SupportsShouldProcess\|PSCmdlet\|^param(' script.ps1
```

Should return no matches. Also check for:
- `[string]`, `[int]`, `[switch]`, `[bool]` — only acceptable inside helper functions, never at top level
- `$PSCmdlet.ShouldProcess` — must be absent
- `-WhatIf` references — must be absent
- `Write-Host` — must be absent (Action1 captures it into the pipeline, corrupting return values)
- `Write-Output` inside functions that `return` a value — must be replaced with `[Console]::Out.WriteLine`
- `[Console]::Out.WriteLine` for any output format that must be byte-identical (JSON, discovery payloads)
- `elseif` — must be absent (use `if {} else {}` or `switch`)
- `#` comments in the script body — remove entirely (description belongs in Action1 UI)
- Multiline pipelines — must all be on a single line

## Self-Contained Deploy Pattern

Action1 runs scripts in isolation — you can't chain scripts or require a pre-install step. If a deploy script throws because a prerequisite is missing, the user gets a cascading error wall and has to manually install first, then re-run.

### The pattern

Convert a "prerequisite check → throw" into "detect → install if missing → proceed":

```powershell
# ❌ Before: throws if prerequisite missing
function Get-PrerequisitePaths {
    $service = Get-CimInstance Win32_Service -Filter "Name='My Service'"
    if (-not $service) {
        throw "My Service is not installed. Install it before running this script."
    }
    # ... parse paths from $service.PathName ...
    return [PSCustomObject]@{ ... }
}

# ✅ After: returns $null, caller handles install
function Get-PrerequisitePaths {
    $service = Get-CimInstance Win32_Service -Filter "Name='My Service'" -ErrorAction SilentlyContinue
    if (-not $service) {
        return $null      # ← caller decides what to do
    }
    # ... parse paths from $service.PathName ...
    return [PSCustomObject]@{ ... }
}

# Main flow: detect → install if missing → proceed
$paths = Get-PrerequisitePaths

if (-not $paths) {
    Write-Info "Prerequisite not found. Installing ..."
    Install-Prerequisite -MsiUrl $MsiUrl -InstallDir $InstallDir -LogPath $LogPath

    # Re-read after install
    $paths = Get-PrerequisitePaths
    if (-not $paths) {
        throw "Install appeared to succeed but prerequisite still not found. Check log: $LogPath"
    }
}
else {
    Write-Info "Prerequisite already present."
}

# Now safe to use $paths
$configPath = $paths.ConfigPath
```

### When to apply

- **Action1 deploy scripts** — always. You can't pre-install in Action1, every script must be self-contained.
- **Interactive scripts** — optional. The user can run two scripts, but the self-contained version is a better experience.

### What to keep separate

Keep the install logic in a dedicated function (`Install-Prerequisite`) — don't inline it into the main flow. This makes the script readable and the install retryable on failure.

### MSI install pattern (Windows)

A hardened MSI install function that handles the most common failure modes — non-admin execution, truncated downloads, stale previous installs, and exit code 1603.

```powershell
function Install-Prerequisite {
    [CmdletBinding()]
    param(
        [string]$MsiUrl,
        [string]$InstallDir,
        [string]$LogPath
    )
    $ErrorActionPreference = 'Stop'

    # Must run as admin for MSI install
    $principal = [Security.Principal.WindowsPrincipal]::new(
        [Security.Principal.WindowsIdentity]::GetCurrent()
    )
    if (-not $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
        throw 'This script must run as Administrator to install the MSI.'
    }

    $msiPath = Join-Path $env:TEMP 'prerequisite.msi'

    Write-Info "Downloading from $MsiUrl ..."
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    $webClient = New-Object System.Net.WebClient
    $webClient.DownloadFile($MsiUrl, $msiPath)
    $webClient.Dispose()

    if (-not (Test-Path -LiteralPath $msiPath)) {
        throw "Download failed — MSI not found at $msiPath"
    }

    # Validate MSI is not truncated (real MSIs are 5+ MB, error pages are KB)
    $msiFile = Get-Item -LiteralPath $msiPath
    $minimumSize = 5MB
    if ($msiFile.Length -lt $minimumSize) {
        throw "Downloaded MSI is too small ($($msiFile.Length) bytes). " +
              "Expected at least $minimumSize bytes. The download may have " +
              "returned an error page instead of the MSI."
    }
    Write-Info "Downloaded to $msiPath ($($msiFile.Length) bytes)"

    # Pre-cleanup: stop service, kill stale processes, uninstall previous version
    $existing = Get-CimInstance Win32_Service -Filter "Name='Prerequisite'" -ErrorAction SilentlyContinue
    if ($existing) {
        Write-Info 'Stopping previous service ...'
        Stop-Service -Name 'Prerequisite' -Force -ErrorAction SilentlyContinue
        Start-Sleep -Seconds 2
        Get-Process -Name 'prerequisite' -ErrorAction SilentlyContinue | Stop-Process -Force
    }

    # Also check for stale processes outside the service
    $staleProcs = Get-Process -Name 'prerequisite' -ErrorAction SilentlyContinue
    if ($staleProcs) {
        $staleProcs | Stop-Process -Force
    }

    # Uninstall any previous product via its GUID
    $existingProduct = Get-CimInstance Win32_Product `
        -Filter "Name LIKE '%Prerequisite%'" -ErrorAction SilentlyContinue
    if ($existingProduct) {
        Write-Info "Uninstalling existing product ..."
        $uninstallArgs = @('/x', $existingProduct.IdentifyingNumber, '/qn', '/norestart')
        $uninstallProc = Start-Process -FilePath msiexec.exe `
            -ArgumentList $uninstallArgs -Wait -PassThru -NoNewWindow
        Start-Sleep -Seconds 3
    }

    Write-Info "Installing (this may take a minute) ..."
    $proc = Start-Process -FilePath msiexec.exe -ArgumentList @(
        '/i', "`"$msiPath`"", '/qn', '/norestart',
        "INSTALLFOLDER=`"$InstallDir`"",
        '/lvx*', "`"$LogPath`""   # ← verbose logging, essential for debugging 1603
    ) -Wait -PassThru -NoNewWindow

    if ($proc.ExitCode -ne 0 -and $proc.ExitCode -ne 3010) {
        # 3010 = reboot required, still a successful install
        Write-Info "MSI install failed with exit code $($proc.ExitCode). " +
                   "Check verbose log: $LogPath"
        throw "MSI install failed with exit code $($proc.ExitCode). Check log: $LogPath"
    }

    Remove-Item -LiteralPath $msiPath -Force -ErrorAction SilentlyContinue
    Start-Sleep -Seconds 3   # give service time to register
}
```

**What each hardening step catches:**

| Guard | Catches |
|-------|---------|
| Admin privilege check | User running without elevation — most common 1603 cause on desktops |
| MSI file size check | Truncated download, error page saved as `.msi`, cached empty response |
| Pre-cleanup (stop service) | File-lock conflict from a running instance |
| Pre-cleanup (kill stale processes) | Orphaned process from a failed prior install |
| Pre-cleanup (msiexec /x uninstall) | Corrupt or half-installed previous version blocking the new one |
| `/lvx*` verbose logging | Without this, the MSI log says nothing useful for 1603 |
| Log-before-throw | Action1 captures stdout — a throw alone may not surface the error reason |
|| `[CmdletBinding()]` + explicit `$ErrorActionPreference = 'Stop'` in function | Ensures the `throw` actually terminates the script and doesn't let it continue with null paths |
|| Multi-source URL resolution | GUID-path expiry when Microsoft re-releases a tool — single hardcoded URL 404s silently mid-deployment |

### MSI exit code 1603 — troubleshooting

Exit code **1603** is a generic "fatal error during installation". The verbose MSI log (`/lvx*`) contains the real reason. Look for lines like:

| Log message | Likely cause |
|-------------|-------------|
| `Privilege not held` | Not running as Administrator |
| `Error 1920. Service 'Zabbix Agent 2' failed to start` | Service start failed post-install |
| `Installation succeeded but Service_Start failed` | Service account issue or path problem |
| `Error 1935. An error occurred during installation of assembly component` | VC++ redistributable missing |
| `Cannot access the Windows Installer service` | msiserver stopped or in a bad state |
| `File in use` / `Shared violation` | Process holds a lock on a file |
| `Another version of this product is already installed` | Previous version blocking — uninstall first |
| `Installation failed, rolled back` | Something triggered a rollback — scroll up to the first error |

**Fixes by cause:**

1. **Not admin** — Run PowerShell as Administrator
2. **Stale previous version** — Check Programs and Features, uninstall first
3. **Corrupt MSI** — Re-download; the script now validates file size to catch truncation
4. **Service start fails** — Check event log for service startup errors
5. **VC++ missing** — Install the Visual C++ Redistributable for VS 2015-2022 (x64)
6. **File in use** — Reboot and retry
7. **Windows Installer service** — `Start-Service msiserver` or reboot

### Pitfalls for the MSI install function

- **`[CmdletBinding()]` is safe inside a helper function** — Action1's restriction only applies to the top-level script param() block. Functions can use `[CmdletBinding()]` and `param()` with types without issue. This lets you enforce `$ErrorActionPreference = 'Stop'` per-function.
- **Always write a log message before `throw`** — `throw` alone may not surface during Action1 execution; a preceding `Write-Info` ensures the context is visible in stdout.
- **MSI exit code 3010** = reboot required, install succeeded. Don't treat it as failure.
- **Don't trust `$proc.ExitCode` from `Start-Process -Wait` blindly** — in rare cases (msiexec spawning a child), the exit code may not propagate. The hardened pattern above mitigates this with pre-cleanup and post-install presence check.

### Resilient download URLs (Microsoft GUID-path expiry)

Microsoft's `download.microsoft.com` GUID paths change when the tool is re-released — a hardcoded URL gets no redirect, just a 404. The download function should resolve from multiple sources in priority order instead of relying on a single baked-in URL.

```powershell
$Urls = @()

# 1. Resolve from winget-pkgs community manifest (updated when MS publishes a new build)
try {
    $wc = New-Object System.Net.WebClient
    $wc.Headers.Add('User-Agent', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)')
    $manifestUrl = 'https://raw.githubusercontent.com/microsoft/winget-pkgs/master/manifests/m/Microsoft/OfficeDeploymentTool/Microsoft.OfficeDeploymentTool.yaml'
    $yaml = $wc.DownloadString($manifestUrl)
    $m = [regex]::Match($yaml, 'https://download\\.microsoft\\.com/[^ ]*officedeploymenttool[^ ]*\\.exe')
    if ($m.Success) { $Urls += $m.Value }
} catch { [Console]::Out.WriteLine("[WARN] winget-pkgs resolve failed: $($_.Exception.Message)") }

# 2. Fall back to known GUID paths (most recent first)
$Urls += 'https://download.microsoft.com/download/6c1eeb25-cf8b-41d9-8d0d-cc1dbc032140/officedeploymenttool_20326-20112.exe'
$Urls += 'https://download.microsoft.com/download/6c1eeb25-cf8b-41d9-8d0d-cc1dbc032140/officedeploymenttool_20228-20124.exe'

# 3. Try each until one lands (size-check against error-page truncation)
$downloaded = $false
$dest = Join-Path $env:TEMP 'tool.exe'
foreach ($u in $Urls) {
    try {
        $wc.DownloadFile($u, $dest)
        if ((Get-Item -LiteralPath $dest).Length -gt 1MB) { $downloaded = $true; break }
    } catch { [Console]::Out.WriteLine("[INFO] $u failed: $($_.Exception.Message)") }
}
if (-not $downloaded) {
    Write-Output 'FAILED: no download URL worked — check https://www.microsoft.com/en-us/download/details.aspx?id=49117 for current ODT build.'
    exit 1
}
```

**When to apply:**
- Any Microsoft tool published via `download.microsoft.com` (ODT, MSIs, standalone exes).
- Any third-party tool that changes download GUIDs without redirecting old paths.

**What each layer catches:**

| Layer | Catches |
|-------|---------|
| Winget-pkgs manifest resolve | Microsoft re-release without notice — community manifest updates before your hardcoded URL breaks |
| Named fallback GUID paths | winget-pkgs manifest unreachable (no internet, rate-limited, GitHub outage) |
| Size check (>1MB) | Download returned an error-page HTML saved as `.exe` (a few KB) instead of the real file |
| Loop-with-break + error swallow | One URL 404s — the next in the list is tried automatically |

**Key detail:** The winget-pkgs manifest URL targets `microsoft/winget-pkgs` repo. The path `manifests/m/Microsoft/OfficeDeploymentTool/Microsoft.OfficeDeploymentTool.yaml` is a **latest-version alias** in that repo — it always points to the current build without needing to discover the version number.

## Embedding Companion Files (Scripts, Configs, Templates)

Action1 runs a single script — you can't chain scripts or pre-deploy supporting files. When your deployment needs to place companion files (monitoring scripts, agent configs, templates, scheduled-task scripts) alongside the main script, embed them as base64:

### Why base64, not here-strings

A companion file may contain:
- `$variables` that PowerShell would interpolate
- Backticks, quotes, or other special characters
- PowerShell code itself (if you're deploying a `.ps1`)

Base64 avoids *all* escaping issues — the embedded string is pure alphanumeric characters.

### The pattern

```powershell
# --- 1. Base64-encode the companion file (do this at build time) ---
# bash:    base64 -w0 companion.ps1 > companion.b64
# pwsh:    [Convert]::ToBase64String([IO.File]::ReadAllBytes('companion.ps1')) | Set-Content companion.b64

# --- 2. Embed in the Action1 script ---
$CompanionBase64 = @'
<base64 string here>
'@

# --- 3. Write to disk ---
$TargetDir = 'C:\Program Files\Zabbix Agent 2\scripts'
$TargetPath = Join-Path $TargetDir 'companion.ps1'

New-Item -ItemType Directory -Path $TargetDir -Force | Out-Null
[IO.File]::WriteAllText($TargetPath, [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String($CompanionBase64)))
Write-Info "Wrote $TargetPath"

# --- 4. Verify the file landed (size check) ---
$item = Get-Item -LiteralPath $TargetPath
if ($item.Length -lt 500) {
    Write-Output "FAILED: $TargetPath is only $($item.Length) bytes - write did not land correctly."
    exit 1
}
```

### Always self-test the deployed script

After writing a companion script, run it directly to confirm it works on the target environment:

```powershell
# --- 5. Self-test the deployed script ---
$testOutput = & powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File $TargetPath -Mode discover
if ($LASTEXITCODE -eq 0 -and $testOutput -is [string] -and $testOutput.StartsWith('[')) {
    Write-Info 'Companion script self-test OK (returned expected output).'
} else {
    Write-Output "WARNING: self-test returned exit code $LASTEXITCODE. Output was: $testOutput"
}
```

Self-testing catches:
- Execution Policy blocking (need `-ExecutionPolicy Bypass`)
- Missing dependencies the script expects
- Path issues (the script can't find its own references)
- Permission issues the first write didn't surface

### Round-trip verification (build-time)

Before embedding, verify the base64 payload decodes to the original:

```bash
# After embedding, extract and decode
python3 -c "
import base64, re
script = open('deploy.ps1').read()
b64 = re.search(r'\$CompanionBase64 = @\'\n(.*?)\n\'@', script, re.S).group(1)
decoded = base64.b64decode(b64).decode()
original = open('companion.ps1').read()
assert decoded == original, 'round-trip mismatch'
print('round-trip OK')
"
```

### Service restart for config changes

If the companion file is a config (*.conf, *.ini, *.yaml) that a service reads at startup, restart the service after writing:

```powershell
Restart-Service -Name 'Zabbix Agent 2' -Force
Start-Sleep -Seconds 3
$svc = Get-Service -Name 'Zabbix Agent 2'
if ($svc.Status -ne 'Running') {
    Write-Output "FAILED: service did not come back Running."
    exit 1
}
```

### Config file Include directive: always use relative paths

When your deploy script modifies a Zabbix agent config file to add a `zabbix_agent2.d` Include directive, the path format matters:

```ini
# ❌ Unquoted absolute path with spaces → parse error
Include=C:\Program Files\Zabbix Agent 2\zabbix_agent2.d\*.conf

# ❌ Quoted absolute path → Zabbix prepends its config directory, doubling the path
#     Result: "C:\Program Files\Zabbix Agent 2\"C:\Program Files\Zabbix Agent 2\zabbix_agent2.d\*.conf""
Include="C:\Program Files\Zabbix Agent 2\zabbix_agent2.d\*.conf"

# ✅ Relative path → resolves against the config file's own directory on any host
Include=.\zabbix_agent2.d\*.conf
```

**Why relative works:** Zabbix Agent 2 resolves `Include` paths relative to the config file's directory. The `.` prefix is the config directory itself — no spaces, no quotes, no platform assumptions.

**The `Ensure-IncludeDirective` function pattern:** When your deploy script needs to ensure the Include directive is present, write a function that:
1. Reads the full config file
2. Scans for any active (non-commented) `Include=` line pointing at `zabbix_agent2.d`
3. If it finds an absolute path (either quoted or unquoted), removes it with a backup
4. If the correct relative Include is not present, appends it
5. Is idempotent — re-running on a healthy config changes nothing

```powershell
function Ensure-IncludeDirective {
    param([string]$MainConfPath, [string]$ConfDir, [string]$RootDir)
    $backup = "$MainConfPath.bak-$(Get-Date -Format 'yyyyMMdd-HHmmss')"
    [Console]::Out.WriteLine("[INFO] Ensuring Include directive in $([System.IO.Path]::GetFileName($MainConfPath)) ...")
    $content = Get-Content -LiteralPath $MainConfPath -Raw
    $lines = $content -split "`r?`n"
    $changed = $false

    # Remove broken absolute Includes (both quoted and unquoted forms)
    $newLines = @()
    foreach ($line in $lines) {
        $trimmed = $line.Trim()
        if ($trimmed -match '^Include\s*=\s*["\']?C:\\Program Files\\Zabbix Agent 2\\zabbix_agent2\.d\\') {
            if (-not $changed) { Copy-Item -LiteralPath $MainConfPath $backup -Force }
            [Console]::Out.WriteLine("[WARN] Removed broken absolute Include line(s) (backup: $backup)")
            $changed = $true
            continue
        }
        $newLines += $line
    }

    # Check if correct relative Include already present
    $hasInclude = $false
    foreach ($line in $newLines) {
        if ($line.Trim() -eq 'Include=.\zabbix_agent2.d\*.conf') {
            $hasInclude = $true
            break
        }
    }

    if (-not $hasInclude) {
        if (-not $changed) { Copy-Item -LiteralPath $MainConfPath $backup -Force }
        $newLines += "Include=.\zabbix_agent2.d\*.conf"
        [Console]::Out.WriteLine("[ OK ] Include=.\zabbix_agent2.d\*.conf appended to $([System.IO.Path]::GetFileName($MainConfPath)) (backup: $backup)")
        $changed = $true
    }

    if ($changed) {
        [System.IO.File]::WriteAllLines($MainConfPath, $newLines, [System.Text.ASCIIEncoding]::new())
    } else {
        [Console]::Out.WriteLine("[ OK ] Include directive for zabbix_agent2.d already present — no changes")
    }
}
```

**Test this function across these scenarios:**
- Config with broken absolute Includes (both forms) → exactly 1 relative Include, all other settings preserved
- Config with correct relative Include already → no changes
- Fresh config with no Include → appends the correct one
- Re-run on any of the above → idempotent (no second backup, no duplicate)

### When to use this pattern

- Deploying a Zabbix discovery script + its UserParameter config
- Placing a scheduled-task PowerShell script + its XML task definition
- Dropping a monitoring script into a vendor's expected scripts directory
- Any time your Action1 deploy needs more than one file on disk

## Pitfalls

1. **A simple `param([string]$Message)` inside a helper function** — some Action1 environments tolerate this, others don't. Safer to use `$args[0]`.
2. **Trailing whitespace or Unicode BOM** — Action1 may fail silently on BOM. Save as ASCII or UTF-8 without BOM.
3. **LF vs CRLF line endings** — Action1 runs on Windows, but the git repo may store LF. Git can auto-convert on checkout via `.gitattributes`. The script will work either way on the Windows target.
4. **Path quoting** — Use single quotes for literal paths, double quotes for interpolated ones. Action1 handles both, but nested quotes in `Start-Process -ArgumentList` need careful escaping.
5. **Write-Host pipeline pollution** — Action1's runner captures `Write-Host` into the captured script output stream. This is **not** the same as interactive PowerShell 5.1 where `Write-Host` writes to the host console. Treat `Write-Host` as same as `Write-Output`: both pollute the return value of a function. Always use `[Console]::Out.WriteLine` for logging inside functions that return a value.
6. **Backup files inside directory-form Include** — If `zabbix_agent2.conf` uses `Include=<dir>` (without `*.conf`), placing a `.bak` file inside that directory causes the agent to parse it as a config file, and duplicate UserParameter keys stop the agent from starting. Always back up outside the Include directory (e.g., `ssl-monitor-backups/` at the agent root level).
7. **`-Force` should still back up existing files** — a `-Force` flag is meant to skip the "identical content" check, not to skip the backup. Always back up the pre-existing file before overwriting, regardless of `-Force`.
8. **Zabbix config Include directive path format** — When writing a deploy script that modifies `zabbix_agent2.conf` to add an Include directive, use ONLY the relative path form. An unquoted absolute path with spaces causes a parse error. A quoted absolute path causes Zabbix to prepend its config directory, doubling the path. The relative path works on any host — it resolves against the config file's own directory. When writing an `Ensure-IncludeDirective` function, detect and strip both broken absolute-forms before appending the relative one.

## Win32_ComputerSystem.UserName — empty when no console session is active

`Win32_ComputerSystem.UserName` returns an empty string when no one is interactively signed into the console — the machine is at the login screen, locked by a different user via `tscon`, or is a headless/server-core VM with no interactive session at all.

**This is not a script bug.** It is the normal behavior of the CIM property. Action1 custom reports that include `UserName` will get empty cells for endpoints that have no active console session.

### Always include a fallback in any custom report script

```powershell
$user = (Get-CimInstance -ClassName Win32_ComputerSystem).UserName
if (-not $user) { $user = 'none' }
```

This makes the output column predictable across the fleet — every endpoint produces a usable value.

### At the API layer (Linux pull)

When pulling the same data via the Action1 REST API (see `references/action1-rest-api.md`), the API returns the raw CIM value — still empty when no one is logged in. The fallback must be applied client-side in your Python/bash script, not in Action1.

### Fallback also needed for Win32_ComputerSystem.PartOfDomain

If the report also checks `PartOfDomain`, be aware that this property has an independent emptiness pattern: it is `null` on workgroup machines, not `$false`. The `if (-not $prop)` fallback covers both cases because `$null` and `''` both coerce to `$false`.