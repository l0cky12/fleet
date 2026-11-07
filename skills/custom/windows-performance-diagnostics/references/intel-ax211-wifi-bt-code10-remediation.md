# Intel AX211 Wi-Fi+BT Combined Failure - Code 10 Remediation

Verified workflow from a Dell Precision 7680 (Win11 Ent 25H2) where both Wi-Fi and Bluetooth dropped intermittently and a radio toggle restored each temporarily.

## Diagnosis signature

- BT radio (`USB\VID_8087&PID_0033`, Intel Wireless Bluetooth) PnP Status `Error`, **ProblemCode 10** with **NTSTATUS 3221225630 = 0xC000009E = STATUS_DEVICE_POWER_FAILURE**. This is verbatim the case in Intel support article 000031150 for Intel Wireless Bluetooth.
- WLAN-AutoConfig Event **8003 with reason "The network is disconnected by the driver"** - driver-initiated drops. (Other 8003 reasons to disregard as noise: "policy disabling auto connect" = the user's radio toggle itself; "user wants to establish a new connection" = SSID switching.)
- Bursts of WLAN 11004/11010/11005 (security stopped/started/succeeded) without 8001/8003 = full WPA2 re-association cycles; user perceives a stall/disconnect. With a single visible BSSID, roaming is ruled out; think sleep/wake cycling or driver-initiated reassociation.
- Wi-Fi and BT share the same AX211 silicon/CNVi link - a failing BT side drags Wi-Fi down. Both radios dropping together points at the module/driver, not the AP.

## Key facts (verified against Intel sources, Sep 2026)

- Intel ships **matched Wi-Fi+BT driver pairs** (e.g. Wi-Fi 24.40.0.4 + BT 24.40.0.3 = the April 2026 pair). A version mismatch is ruled out when both match; check pairing before blaming mismatch. Wi-Fi drivers since 23.170.0 are validated for Win11 25H2. Latest Wi-Fi at session time: 24.60.0 (Aug 2026). Always re-check intel.com/download/18231 (Wi-Fi IT-admin pack) and /18649 (BT) for current versions.
- Intel article 000005879: the Device Manager "Allow the computer to turn off this device" checkbox affects only suspend/hibernate, not runtime Wi-Fi power management - and on the AX211 it reports `Unsupported`. Do not chase this checkbox.
- Wireless Adapter Power Saving Mode Medium on DC is documented (Aruba/Intel 000054799) to cause packet loss on Intel AX cards on battery; AC Max Performance is fine. Fix: `powercfg /setdcvalueindex scheme_current sub_wireless 0` then `powercfg /setactive scheme_current`.
- AX211 is CNVio2 - NOT replaceable with off-the-shelf Wi-Fi 7 PCIe cards (BE200/BE201). Hardware-failure path = OEM warranty service or a USB BT dongle as stopgap.

## Fix ladder (Code 10 / STATUS_DEVICE_POWER_FAILURE)

1. **Cold reboot first** - full shutdown, unplug AC, hold power button 30s, repower. Intel calls this "the first approach"; community reports confirm it clears many Code 10/43 cases. Zero risk.
2. **Matched driver pair update** - backup first (`pnputil /export-driver * C:\DriverBackup-Ax211`), then install the matched Intel Wi-Fi + BT packages in ONE window, reboot once. Never update only one radio. Rollback: `pnputil /add-driver "C:\DriverBackup-Ax211\*.inf" /subdirs /install`.
3. **OEM BIOS update** (suspend BitLocker; one-way, needs sign-off), then if needed reinstall the BT device only: `pnputil /remove-device <instance>` + `pnputil /scan-devices` (do NOT check "delete driver software" in the devmgmt equivalent).
4. Check BIOS setup (F2) for a disabled BT setting - produces the same Code 10.
5. If Code 10 survives all of the above: suspect the module/CNVi link. Full clean install of both drivers, then OEM warranty service; USB BT dongle as stopgap.

Verification: BT Status OK / ProblemCode 0 (`Get-PnpDeviceProperty -KeyName DEVPKEY_Device_ProblemCode`), zero driver-initiated 8003s over 48-72h, no radio toggles needed.

## Read-only Action1 diagnostic script pattern

A full working PS 5.1 read-only script was authored and saved at `/home/liam/nomma-wifi-bt-disconnect-diagnostic.ps1` (session 2026-09-01). Structure to reuse for this class of task:
- Sections: system header (host/model/OS build+UBR via registry CurrentVersion, uptime, SYSTEM vs user context) / Wi-Fi adapter+driver (`Win32_PnPSignedDriver`) + `netsh wlan show interfaces|drivers|networks` / power management (PnPCapabilities, MSPower_DeviceEnable WMI, Get-NetAdapterPowerManagement, powercfg wireless subsection) / Bluetooth (PnP Class Bluetooth, driver, bthserv, USB selective suspend if USB-attached) / event logs 48h (WLAN-AutoConfig 8000/8001/8002/8003 counts + top-ID triage; BT logs + System provider filter) / `netsh wlan show wlanreport` (the ONLY disk write - user-approved; fixed path C:\ProgramData\Microsoft\Windows\WlanReport\wlan-report-latest.html) / sanity checks (boot vs first disconnect).
- PS 5.1 constraints: no ternary/null-coalescing; `${i}:` form when colon follows a variable; ASCII hyphens only (em dashes corrupt on copy); per-section try/catch with `[ERROR]` continuation so one failure never aborts the run; `=====` section separators for clean Action1 console paste.
- Event triage: count 8003s and read the reason text (driver vs AP vs user vs policy); cap listed events (~200) but print total counts.

## Pitfalls

- `Get-NetAdapter -Physical` filtering for Wi-Fi: `PhysicalMediaType -eq 'Native 802.11'`. **`'802.3'` is ETHERNET** - matching it selects wired NICs on dual-NIC machines and all downstream driver/power queries report the wrong device. (This exact bug was caught in review of a specialist-authored script.)
- `MSPower_DeviceEnable` in root\wmi often returns no instance for modern AX drivers - do not treat absence as a finding.
- `Get-PnpDevice -Class Bluetooth` lists mostly enumerators/endpoints with Status `Unknown` - only the `USB\VID_8087` radio entry is the physical device; its Status/ProblemCode is the real signal.
- USB selective suspend GUID query may return nothing (hidden setting) - caveat in output rather than assert.
- "Status: Error" without the code is insufficient - always capture `DEVPKEY_Device_ProblemCode` + `DEVPKEY_Device_ProblemStatus` (convert NTStatus decimal to hex: 3221225630 -> 0xC000009E).
