# 4624 Interactive Logon Detection (Action1-Compatible)

## FilterXPath Pattern

For Security event 4624 (logon), filter server-side by LogonType to avoid the
MaxEvents post-filter pitfall:

```powershell
$latest = Get-WinEvent -LogName Security -FilterXPath "*[System[(EventID=4624)] and EventData[Data[@Name='LogonType'] and (Data[@Name='LogonType']='2' or Data[@Name='LogonType']='11')]]" -MaxEvents 1 -ErrorAction Stop
```

| LogonType | Meaning |
|-----------|---------|
| 2  | Interactive (local keyboard/screen) |
| 10 | Remote (RDP) |
| 11 | Cached interactive (no DC reachable) |

`-MaxEvents 1` with `-FilterXPath` returns the **single newest** event matching
the filter (server-side sort, no post-filter window).

## Pitfall: MaxEvents 500 post-filter

```powershell
# ❌ Broken: newest 500 events, then filter
$latest = Get-WinEvent -FilterHashtable @{LogName='Security'; Id=4624} -MaxEvents 500 |
    Where-Object { $_.Properties[8].Value -eq 2 -or $_.Properties[8].Value -eq 11 } |
    Sort-Object TimeCreated -Descending | Select-Object -First 1
```

On busy domain machines, the newest 500 4624 events are mostly network/service
logons (type 3/5). The actual interactive logon may be older and silently missed
→ UNKNOWN misreport. Always use `-FilterXPath` with `-MaxEvents 1` for the newest
matching event only.

## AD lastLogonTimestamp with DirectorySearcher

Self-reporting from a domain-joined machine (no RSAT/AD module required):

```powershell
$adLastLogon = 'UNKNOWN';
try {
    Add-Type -AssemblyName System.DirectoryServices -ErrorAction Stop;
    $searcher = New-Object System.DirectoryServices.DirectorySearcher;
    $searcher.Filter = "(&(objectCategory=computer)(sAMAccountName=$($env:COMPUTERNAME)`$))";
    $searcher.PropertiesToLoad.Add('lastLogonTimestamp') | Out-Null;
    $result = $searcher.FindOne();
    if ($result) {
        $raw = $result.Properties['lastLogonTimestamp'][0];
        if ($raw) { $adLastLogon = [DateTime]::FromFileTime($raw).ToString('yyyy-MM-dd HH:mm'); };
    };
} catch { };
```

Key details:
- `objectCategory=computer` and `sAMAccountName=$COMPUTERNAME$` — the trailing `$`
  identifies computer objects in AD.
- `lastLogonTimestamp` is an Int64 FileTime — `[DateTime]::FromFileTime` converts
  correctly. Unlike `lastLogon` (V1, not replicated), `lastLogonTimestamp` is
  replicated across DCs with ~9-14 day replication lag tolerance.
- Report-only: never filter machines on this value (replication lag means a DC
  may report a stale value).

## CIM model/serial detection

```powershell
$model = (Get-CimInstance -ClassName Win32_ComputerSystem).Model;
$serial = (Get-CimInstance -ClassName Win32_BIOS).SerialNumber;

if ($model -notmatch 'Latitude 5540|Latitude 5550') { exit 0; };
```

`-notmatch` regex-style: separate multiple model patterns with pipe. Case-insensitive
by default in PowerShell.

## Date format conversion

`lastLogonTimestamp` comes as Int64 FileTime → convert with `[DateTime]::FromFileTime`:

```powershell
[DateTime]::FromFileTime($raw).ToString('yyyy-MM-dd HH:mm')
```

TimeCreated from Get-WinEvent is already a `[DateTime]` — just format:

```powershell
$latest.TimeCreated.ToString('yyyy-MM-dd HH:mm')
```
