# Bluetooth Adapter Failure Triage

## Trigger and evidence pattern

Use this when Windows System logs contain repeated `BTHUSB` Event ID 3 (adapter command timeout) or Event ID 7 (hardware/vendor error), particularly with Kernel-PnP Event ID 219 / `WUDFRd` warnings.

- `BTHUSB` 3: the adapter did not respond to a command; investigate controller, USB transport, firmware, power, and driver path.
- `BTHUSB` 7: hardware/vendor-specific adapter error; repeated events materially increase concern.
- `BTHUSB` 18: link-key storage warning; usually informational and not the cause of controller timeouts.
- `Kernel-PnP` 219 / `WUDFRd`: potentially relevant, but correlate the exact device instance before treating it as causal.
- Absence of SCM 7035/7036 naming `Bluetooth Support Service` (`bthserv`) does not support a service-stop diagnosis. SCM 7036 for `Netwtw14` is typically WLAN-related.

## Interpret PnP output carefully

`Get-PnpDevice -Class Bluetooth` may show only Microsoft Bluetooth Enumerator, RFCOMM, BLE service entries, and paired peripherals. These are logical/protocol or endpoint entries, not necessarily the physical radio. `Status = Unknown` on these entries is not a reliable hardware-health result. A missing signed-driver result can mean the physical radio is absent or the query matched only enumerators; it does not prove no driver is installed.

WUDFRd IDs from an event message must be correlated directly against `Win32_PnPEntity` `DeviceID`/`HardwareID`. Do not infer WUDFRd from a PnP `Service` property.

## Read-only PowerShell 5.1 checks

```powershell
$BluetoothClassGuid = 'e0cbf06c-cd8b-4647-bb8a-263b43f0f974'
Get-PnpDevice -PresentOnly | Where-Object {
    $_.Class -eq 'Bluetooth' -or $_.ClassGuid -eq $BluetoothClassGuid
} | Sort-Object Status,FriendlyName |
    Format-List Status,Problem,Class,ClassGuid,InstanceId,FriendlyName,Manufacturer

Get-CimInstance Win32_PnPEntity | Where-Object {
    $_.PNPClass -eq 'Bluetooth' -or $_.Name -match 'Bluetooth|Wireless|Intel|Dell' -or $_.DeviceID -match '8087|0A5C|BTH'
} | Select-Object Name,Status,PNPClass,Present,ConfigManagerErrorCode,Manufacturer,DeviceID,HardwareID,CompatibleID,Service | Format-List

Get-CimInstance Win32_PnPSignedDriver | Where-Object {
    $_.DeviceName -match 'Bluetooth|Wireless|Intel|Dell' -or $_.DeviceID -match '8087|0A5C|BTH'
} | Select-Object DeviceName,DeviceID,Manufacturer,DriverProviderName,DriverVersion,DriverDate,InfName,IsSigned,Started,Status | Format-List

Get-CimInstance Win32_Service -Filter "Name='bthserv'" | Select-Object Name,DisplayName,State,StartMode,StartName,Started,ExitCode,ProcessId,PathName | Format-List

$ids = @('HID\VID_8087&PID_0AC2','USB\VID_0A5C&PID_5842&MI_01')
foreach ($id in $ids) {
    "`n=== $id ==="
    Get-CimInstance Win32_PnPEntity | Where-Object {
        $_.DeviceID -like "$id*" -or ($_.HardwareID | Where-Object { $_ -like "$id*" })
    } | Select-Object Name,Present,Status,PNPClass,ConfigManagerErrorCode,DeviceID,Service,HardwareID
}
```

For full event text:

```powershell
$start = (Get-Date).AddDays(-30)
Get-WinEvent -FilterHashtable @{LogName='System';ProviderName='BTHUSB';StartTime=$start} |
    Where-Object {$_.Id -in 3,7,18} |
    Select-Object TimeCreated,Id,LevelDisplayName,Message | Format-List

Get-WinEvent -FilterHashtable @{LogName='System';ProviderName='Microsoft-Windows-Kernel-PnP';Id=219;StartTime=$start} |
    Select-Object TimeCreated,Id,LevelDisplayName,Message | Format-List
```

Do not use `CanStart` under `Set-StrictMode` with PowerShell 5.1 `Get-Service` objects; it may not exist and can abort a report. Use `Status`, `StartType`, and `Win32_Service` fields.

## Remediation gates

1. Capture present radio status, problem code, hardware ID, driver provider/version/INF, parent device, `bthserv` state, and complete BTHUSB/WUDFRd messages.
2. Isolate external adapters from docks/hubs and test another direct USB port; disconnect docks and unnecessary USB devices for internal radios. Record sleep/resume, docking, battery, and Bluetooth-audio correlation.
3. Use the exact laptop OEM package, preferably BIOS/UEFI, chipset/USB/Serial IO, Bluetooth/WLAN, then related Intel SST when supplied. Avoid mixing generic vendor packages.
4. If failure began after an update, compare versions and use Roll Back Driver only when timing supports it.
5. Reinstall only the confirmed physical Bluetooth adapter after the known-good OEM package is available. Do not remove paired devices, enumerators, audio/HID devices, or arbitrary Driver Store packages.
6. Test power-management changes only after a sleep/resume or idle correlation and only on the confirmed adapter/parent USB device; do not globally disable USB selective suspend.

## Acceptance evidence

A fix is supported when the physical adapter remains present with `Status = OK`, pairing/reconnect works through restart and sleep/resume, no new BTHUSB 3/7 events occur, and WUDFRd 219 does not recur for the confirmed Bluetooth/transport device. Escalate to OEM support or hardware replacement if BTHUSB 3/7 continue after a known-good OEM driver, direct connection, restart, and isolated testing.
