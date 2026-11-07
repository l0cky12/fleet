# Derive every unique publisher certificate for a vendor from exes installed on this machine
# and print ready-to-paste FilePublisherRule XML blocks. Run as admin on a machine with the
# vendor's apps installed (e.g. a cadet laptop with Photoshop).
#
# Why: AppLocker publisher rules match the exact canonicalized cert subject; hand-typed
# strings silently match nothing. Scanning the real install yields the exact strings.
#
# Usage:
#   .\derive-applocker-publisher-rules.ps1                                   # Adobe defaults
#   .\derive-applocker-publisher-rules.ps1 -ExistingXml .\policy.xml         # skip already-allowed publishers
param(
    [string]$Vendor = 'ADOBE',
    [string[]]$Dirs = @(
        "C:\Program Files\$Vendor",
        "C:\Program Files (x86)\$Vendor",
        "C:\Program Files (x86)\Common Files\$Vendor"
    ),
    [string]$ExistingXml = ''
)

# Publishers already allowed by the existing policy (so you don't emit duplicates)
$existing = @{}
if ($ExistingXml -and (Test-Path $ExistingXml)) {
    [xml]$pol = Get-Content -Raw $ExistingXml
    foreach ($cond in $pol.AppLockerPolicy.RuleCollection | Where-Object Type -eq 'Exe' |
                     Select-Object -ExpandProperty FilePublisherRule) {
        $p = $cond.Conditions.FilePublisherCondition.PublisherName
        if ($p) { $existing[$p] = $true }
    }
}

$files = Get-ChildItem $Dirs -Recurse -Filter *.exe -ErrorAction SilentlyContinue |
    Get-AuthenticodeSignature |
    Where-Object { $_.SignerCertificate.Subject -match $Vendor }

$pubs = $files | ForEach-Object {
    (Get-AppLockerFileInformation -Path $_.Path).Publisher.PublisherName
} | Sort-Object -Unique

$pubs | Where-Object { -not $existing.ContainsKey($_) } | ForEach-Object {
    $id = [guid]::NewGuid()
    "    <FilePublisherRule Id=`"$id`" Name=`"Allow all $Vendor ($_)`" Description=`"`" UserOrGroupSid=`"S-1-1-0`" Action=`"Allow`">
      <Conditions>
        <FilePublisherCondition PublisherName=`"$_`" ProductName=`"*`" BinaryName=`"*`">
          <BinaryVersionRange LowSection=`"*`" HighSection=`"*`" />
        </FilePublisherCondition>
      </Conditions>
    </FilePublisherRule>"
}
