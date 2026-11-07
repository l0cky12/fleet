# PowerShell-on-Windows Pitfalls

Key issues when writing PowerShell scripts for this K-12 Windows environment.
These patterns were discovered while building `Export-IntunePolicies.ps1`.

## 1. CRLF Line Endings Required

PowerShell on Windows will throw parser errors ("Unexpected token '}'", "Missing
Catch or Finally block") on LF-only files. The raw parser reads each line
character-by-character and expects CRLF (`\r\n`).

**Fix:** Add a `.gitattributes` file at the repo root:

```
*.ps1 text eol=crlf
*.bat text eol=crlf
```

To fix an existing file:
```bash
sed -i 's/$/\r/' script.ps1
```

## 2. Execution Policy Blocks Unsigned Scripts

PowerShell's default execution policy (`Restricted`) blocks all `.ps1` files
from running. The error message is:

```
File cannot be loaded. The file is not digitally signed.
You cannot run this script on the current system.
```

**Fix — Option A: One-liner**
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\script.ps1
```

**Fix — Option B: .bat launcher (best for K-12 admins)**
Create a companion `.bat` file that wraps the PowerShell call:

```batch
@echo off
cd /d "%~dp0"
powershell -ExecutionPolicy Bypass -File "script.ps1" -DisableWAM -Clipboard
echo.
echo Press any key to exit...
pause >nul
```

This lets them double-click. No execution policy change required.

**Fix — Option C: Run from cmd.exe**
```cmd
powershell -ExecutionPolicy Bypass -File ".\script.ps1" -DisableWAM
```

## 3. WAM Login Must Be Disabled

Web Account Manager (WAM) causes authentication failures in many enterprise
and K-12 environments. Always add a `-DisableWAM` parameter:

```powershell
Set-MgGraphOption -DisableLoginByWAM $true
Connect-MgGraph -Scopes $scopes -DisableLoginByWAM $true
```

## 4. Custom ClientId for Azure AD Apps

If the user has a specific Azure AD app registered for Graph API access, pass
its ClientId explicitly. The default Microsoft Graph PowerShell app may not be
allowed by tenant Conditional Access policies:

```powershell
Connect-MgGraph -Scopes $scopes -ClientId "your-app-id-here" -DisableLoginByWAM $true
```

## 5. Avoid Beta PowerShell Cmdlets for Intune

`Get-MgDeviceManagementConfigurationPolicy` is a beta cmdlet from
`Microsoft.Graph.Beta.DeviceManagement`. Several versions of the beta module
do NOT ship this specific cmdlet, causing a "not recognized" error despite the
module being installed.

**Fix:** Use `Invoke-MgGraphRequest` (REST API) instead. It ships with
`Microsoft.Graph.Authentication` (always available after `Connect-MgGraph`)
and is version-stable:

```powershell
# Instead of:
$profiles = Get-MgDeviceManagementConfigurationPolicy

# Use:
$response = Invoke-MgGraphRequest -Uri "https://graph.microsoft.com/beta/deviceManagement/configurationPolicies" -Method GET -OutputType PSObject
$profiles = $response.value
```

Available beta endpoints:
- `GET /beta/deviceManagement/configurationPolicies` — config profiles
- `GET /beta/deviceManagement/configurationPolicies/{id}/settings` — per-policy settings
- `GET /beta/deviceManagement/deviceCompliancePolicies` — compliance policies

## 6. Pagination with @odata.nextLink

Graph API returns results in pages (~100 items). The response includes an
`@odata.nextLink` URL when more pages exist:

```powershell
function Invoke-GraphGet {
    param([string]$Uri)

    $allItems = @()
    $nextLink = $Uri

    do {
        $response = Invoke-MgGraphRequest -Uri $nextLink -Method GET -OutputType PSObject
        $allItems += $response.value
        $nextLink = $response.'@odata.nextLink'
    } while ($nextLink)

    return $allItems
}
```

## 7. PowerShell uses [PSCustomObject] for structured output

When building export JSON with readable field names (not raw API field names):

```powershell
$results += [PSCustomObject]@{
    Id                  = $p.id
    Name                = $p.name
    Description         = $p.description
    Technologies        = $p.technologies -join "; "
    Settings            = $settingsJson
}
```

Use `ConvertTo-Json -Depth 10` for nested objects (default depth of 2 truncates
nested properties).

## 8. Encoding Matters for JSON on Windows

Always use `-Encoding utf8` with `Out-File` when writing JSON from PowerShell.
Without this, PowerShell defaults to UTF-16 (LE) which breaks JSON parsers:

```powershell
$results | ConvertTo-Json -Depth 10 | Out-File $jsonPath -Encoding utf8
```
