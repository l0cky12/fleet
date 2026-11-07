# Print a Markdown facts block for this Windows host. Paste the output into
# machines/<host>.md under "Hardware and OS".
#   powershell -ExecutionPolicy Bypass -File scripts\host-facts.ps1
$os  = Get-CimInstance Win32_OperatingSystem
$cs  = Get-CimInstance Win32_ComputerSystem
$cpu = Get-CimInstance Win32_Processor | Select-Object -First 1
$c   = Get-CimInstance Win32_LogicalDisk -Filter "DeviceID='C:'"
$lan = (Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.InterfaceAlias -notmatch 'Loopback|Tailscale|vEthernet' } |
        ForEach-Object { "$($_.InterfaceAlias) $($_.IPAddress)/$($_.PrefixLength)" }) -join '; '
function Ver($cmd) { if (Get-Command $cmd -ErrorAction SilentlyContinue) { (& $cmd --version 2>$null | Select-Object -First 1) } else { 'not installed' } }

@"
<!-- host-facts.ps1 on $env:COMPUTERNAME at $((Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mmZ')) -->
| Fact | Value |
|---|---|
| Hostname | $env:COMPUTERNAME |
| Model | $($cs.Manufacturer) $($cs.Model) |
| OS | $($os.Caption) $($os.Version) |
| CPU | $($cpu.Name.Trim()) ($($cpu.NumberOfLogicalProcessors) threads) |
| Memory | $([math]::Round($cs.TotalPhysicalMemory / 1GB)) GiB |
| C: disk | $([math]::Round($c.Size / 1GB)) GB total, $([math]::Round($c.FreeSpace / 1GB)) GB free |
| LAN | $lan |
| Claude Code | $(Ver claude) |
| Codex | $(Ver codex) |
| Node | $(Ver node) |
| Python | $(Ver python) |
"@
