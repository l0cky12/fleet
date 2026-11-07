# ============================================================
# ADS Stream Audit - MSI/Intune/App directories (Action1 compatible)
# Read-only: lists all NTFS alternate data streams and dumps
# non-standard stream contents for review.
# ============================================================
# Action1 constraints honored:
# - No param() block, no [CmdletBinding()]
# - [Console]::Out.WriteLine for intermediate logging
# - Write-Output only for final result line
# ============================================================

$TargetDir = 'C:\Program Files\Zabbix Agent 2'
$ErrorActionPreference = 'Continue'

$principal = [Security.Principal.WindowsPrincipal]::new(
    [Security.Principal.WindowsIdentity]::GetCurrent()
)
if (-not $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    [Console]::Out.WriteLine("[WARN] Not running as Administrator - some streams may be unreadable.")
}

if (-not (Test-Path -LiteralPath $TargetDir)) {
    Write-Output "FAILED: Target directory not found: $TargetDir"
    exit 1
}

# -------------------------------------------------------------
# Enumerate all streams
# -------------------------------------------------------------
$streams = Get-ChildItem -LiteralPath $TargetDir -Recurse -File |
    ForEach-Object { Get-Item -LiteralPath $_.FullName -Stream * -ErrorAction SilentlyContinue } |
    Where-Object { $_.Stream -ne ':$DATA' }

if (-not $streams) {
    Write-Output "RESULT: No alternate data streams found in $TargetDir"
    exit 0
}

# -------------------------------------------------------------
# Report each non-default stream
# -------------------------------------------------------------
foreach ($s in $streams) {
    [Console]::Out.WriteLine("FILE: $($s.FileName)  STREAM: $($s.Stream)  SIZE: $($s.Length) bytes")
}

# -------------------------------------------------------------
# Dump contents of any stream NOT in the known-benign list
# -------------------------------------------------------------
foreach ($s in $streams) {
    if ($s.Stream -match 'Zone\.Identifier|Win32App_1') { continue }
    $content = Get-Content -LiteralPath $s.FileName -Stream $s.Stream -ErrorAction SilentlyContinue -Raw
    [Console]::Out.WriteLine("---- CONTENT DUMP ----")
    [Console]::Out.WriteLine("FILE: $($s.FileName) STREAM: $($s.Stream)")
    [Console]::Out.WriteLine($content)
}

Write-Output "DONE: $($streams.Count) alternate data stream(s) found. Review output above."
