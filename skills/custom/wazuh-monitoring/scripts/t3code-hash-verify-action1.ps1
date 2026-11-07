$TargetPath = 'C:\Users\JustinJames\AppData\Local\Programs\t3code\T3 Code (Beta).exe'
$Arg = $args[0]
if ($Arg) { $Arg = $Arg.Trim() }
if ($Arg -and $Arg.Length -gt 5) { $TargetPath = $Arg }
$item = Get-Item -LiteralPath $TargetPath -ErrorAction SilentlyContinue
if ($item) {
  $hash = (Get-FileHash -LiteralPath $TargetPath -Algorithm SHA256 -ErrorAction SilentlyContinue).Hash
  $sig = Get-AuthenticodeSignature -LiteralPath $TargetPath -ErrorAction SilentlyContinue
  $signer = ''
  if ($sig -and $sig.SignerCertificate) { $signer = $sig.SignerCertificate.Subject }
  $status = ''
  if ($sig) { $status = $sig.Status }
  $ver = ''
  if ($item.VersionInfo) { $ver = $item.VersionInfo.FileVersion }
  Write-Output "HOST|$env:COMPUTERNAME"
  Write-Output "PATH|$TargetPath"
  Write-Output "SHA256|$hash"
  Write-Output "SIGNER|$signer"
  Write-Output "SIGNATURE_STATUS|$status"
  Write-Output "FILE_VERSION|$ver"
  Write-Output "SIZE|$($item.Length)"
  Write-Output "RESULT|OK"
} else {
  Write-Output "HOST|$env:COMPUTERNAME"
  Write-Output "PATH|$TargetPath"
  Write-Output "EXISTS|NO"
  Write-Output "RESULT|FAILED|file not found"
  exit 1
}
