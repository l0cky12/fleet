# verify-powershell-parse.ps1
# AST parse verification for a .ps1 file. Run cleanly via `pwsh -NoProfile -File`
# (NOT inlined in a double-quoted bash command, which mangles $ vars).
# Usage: pwsh -NoProfile -File verify-powershell-parse.ps1 /path/to/script.ps1
# Exits 0 with "PARSE OK: 0 syntax errors" on a clean parse; exits 1 on parse errors.

param(
    [Parameter(Mandatory = $true)]
    [ValidateNotNullOrEmpty()]
    [string]$Path
)

$ErrorActionPreference = 'Stop'

if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) {
    Write-Output "FILE NOT FOUND: $Path"
    exit 1
}

$tokens = $null
$errors = $null
[System.Management.Automation.Language.Parser]::ParseFile(
    $Path,
    [ref]$tokens,
    [ref]$errors
) | Out-Null

if ($errors -and $errors.Count -gt 0) {
    Write-Output "PARSE ERRORS: $($errors.Count)"
    $errors | ForEach-Object { Write-Output $_.Message }
    exit 1
}
else {
    Write-Output 'PARSE OK: 0 syntax errors'
    exit 0
}