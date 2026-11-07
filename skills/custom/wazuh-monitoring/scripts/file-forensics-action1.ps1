<#
.SYNOPSIS
  Action1-compatible script to collect SHA256 hash + Authenticode signature from a file path
  and print results for triage review.
.DESCRIPTION
  Run this on any Windows endpoint via Action1 to get the evidence needed for Wazuh
  false-positive triage (e.g. verifying T3 Code (Beta).exe, Admin By Request Shell.exe,
  or any unsigned alerting binary). Prints SHA256 hash, signer info, and file metadata.
  READ-ONLY: never modifies the target file.

  Action1 Parameters field: set to the full file path of the binary
  Default (if parameter empty): C:\Program Files (x86)\FastTrack Software\Admin By Request\Shell.exe
#>

# --- CONFIG (user edits here or passes via Action1 Parameters) ---
$TargetPath = 'C:\Program Files (x86)\FastTrack Software\Admin By Request\Shell.exe'

# --- Override from Action1 Parameters ---
$Arg = $args[0]
if ($Arg -and $Arg.Trim().Length -gt 5) {
    $TargetPath = $Arg.Trim()
}

# --- Execution ---
if (-not (Test-Path -LiteralPath $TargetPath)) {
    Write-Output "RESULT: FILE_NOT_FOUND|$TargetPath"
    exit 1
}

# Get SHA256
$hash = (Get-FileHash -LiteralPath $TargetPath -Algorithm SHA256).Hash

# Get signature
$sig = Get-AuthenticodeSignature -LiteralPath $TargetPath -ErrorAction SilentlyContinue

# Get file version
$ver = (Get-Item -LiteralPath $TargetPath).VersionInfo

# Output structured results (pipe-delimited, one per line for easy parsing)
Write-Output "PATH|$TargetPath"
Write-Output "SHA256|$hash"
Write-Output "SIZE_BYTES|$((Get-Item -LiteralPath $TargetPath).Length)"
Write-Output "MODIFIED|$((Get-Item -LiteralPath $TargetPath).LastWriteTime)"

if ($sig) {
    Write-Output "SIGNER|$($sig.SignerCertificate.Subject)"
    Write-Output "ISSUER|$($sig.SignerCertificate.Issuer)"
    Write-Output "NOT_BEFORE|$($sig.SignerCertificate.NotBefore)"
    Write-Output "NOT_AFTER|$($sig.SignerCertificate.NotAfter)"
    Write-Output "SERIAL|$($sig.SignerCertificate.SerialNumber)"
    Write-Output "SIGNATURE_STATUS|$($sig.Status)"
    Write-Output "SIGNATURE_STATUS_MSG|$($sig.StatusMessage)"
} else {
    Write-Output "SIGNER|UNSIGNED"
    Write-Output "SIGNATURE_STATUS|NotSigned"
}

if ($ver) {
    Write-Output "FILE_VERSION|$($ver.FileVersion)"
    Write-Output "PRODUCT_NAME|$($ver.ProductName)"
    Write-Output "COMPANY|$($ver.CompanyName)"
}

Write-Output "RESULT|OK"
