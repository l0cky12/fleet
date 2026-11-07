# Teacher Policy CSP Paths Reference

Compiled from a K-12 teacher Intune policy planning session covering Chrome-first Google Workspace school with CIS L1 baseline. CSP paths verified against Settings Catalog and Administrative Templates in Intune.

---

## Browser (Chrome — Settings Catalog)

| Policy | CSP / Category Path | Values |
|--------|-------------------|--------|
| Safe Browsing Level | Chrome → SafeBrowsingProtectionLevel | 0=NoProtection, 1=Standard, 2=Enhanced |
| Extension Allowlist | Chrome → ExtensionInstallAllowlist | Array of extension IDs |
| Extension Blocklist | Chrome → ExtensionInstallBlocklist | `*` to block all, then allowlist |
| Password Manager | Chrome → PasswordManagerEnabled | true/false |
| Incognito Mode | Chrome → IncognitoModeAvailability | 0=Enabled, 1=Disabled, 2=Forced |
| Startup Pages | Chrome → RestoreOnStartup + RestoreOnStartupURLs | 4=Open URL list |
| Forced Bookmarks | Chrome → ManagedBookmarks | JSON array of {name, url} |
| URL Blocklist | Chrome → URLBlocklist | Array of blocked URLs/patterns |
| URL Allowlist | Chrome → URLAllowlist | Array of allowed URLs |
| Default Browser | Chrome → DefaultBrowserSettingEnabled | true/false |
| Block Add Person | Chrome → BrowserAddPersonEnabled | true/false |
| Developer Tools | Chrome → DeveloperToolsAvailability | 0=Allow, 1=Block direct, 2=Block all |
| Update Policy | Administrative Templates → Google → Google Update → UpdateDefault | 4=Auto silent updates |

## Browser (Edge — Settings Catalog)

| Policy | CSP / Category Path | Values |
|--------|-------------------|--------|
| SmartScreen | Edge → SmartScreenEnabled | true/false |
| SmartScreen PUA | Edge → SmartScreenPuaEnabled | true/false |
| Extension Allowlist | Edge → ExtensionInstallAllowlist | Same pattern as Chrome |
| Password Manager | Edge → PasswordManagerEnabled | true/false |
| InPrivate Mode | Edge → InPrivateModeAvailability | Same as Chrome incognito |
| Startup URLs | Edge → RestoreOnStartupURLs | Same pattern |
| Default Browser | Edge → DefaultBrowserSettingEnabled | false (Chrome is primary) |
| URL Blocklist | Edge → URLBlocklist | Same pattern |
| Enhance Images | Edge → EdgeEnhanceImagesEnabled | false (bandwidth/privacy) |
| New Tab Page | Edge → NewTabPageLocation | URL or about:blank |
| Developer Tools | Edge → DeveloperToolsAvailability | Same as Chrome |

## User Policy

| Policy | CSP / Category Path | Notes |
|--------|-------------------|-------|
| Windows Hello PIN | `./Device/Vendor/MSFT/PassportForWork` or Settings Catalog → Windows Hello for Business | Min 6 char, mixed case + digits, no special chars |
| Credential Guard | Settings Catalog → VBS → EnableCredentialGuard | Requires UEFI lock, hardware support |
| OneDrive KFM | Settings Catalog → OneDrive → SilentlyConfigureOneDriveKFM | Silent redirect Desktop/Docs/Pictures |
| Clipboard History | Settings Catalog → Clipboard → AllowClipboardHistory | Win+V |
| Cloud Clipboard Sync | Same setting — sub-option for cross-device sync | Disable for security |
| Language Lock | Settings Catalog → Regional → PreferredLanguage | en-US |
| Screen Timeout AC | Settings Catalog → Power → DisplayOffTimeoutOnAC | 900s (15 min) for classroom |
| Screen Timeout DC | Settings Catalog → Power → DisplayOffTimeoutOnDC | 600s (10 min) |
| Sleep AC | Settings Catalog → Power → SleepTimeoutOnAC | 1800s (30 min) |
| Sleep DC | Settings Catalog → Power → SleepTimeoutOnDC | 900s (15 min) |
| Lid Close | Settings Catalog → Power → LidSwitchCloseActionPluggedIn / OnBattery | Sleep |

## Computer Policy

| Policy | CSP / Category Path | Notes |
|--------|-------------------|-------|
| BitLocker Recovery Rotation | `./Device/Vendor/MSFT/BitLocker` → Recovery Password Rotation | Rotate on every recovery unlock |
| BitLocker Encryption Method | `./Device/Vendor/MSFT/BitLocker` → EncryptionMethod | XTS-AES 256 |
| Defender Cloud Block | `./Device/Vendor/MSFT/Defender` → CloudBlockLevel | 0=Default, 2=High |
| Defender PUA | `./Device/Vendor/MSFT/Defender` → PUAProtection | 1=Block |
| Network Protection | `./Device/Vendor/MSFT/Defender` → EnableNetworkProtection | 1=Block mode |
| USB Tethering Block | Settings Catalog → Connectivity → BlockUsbTethering | true |
| USB Serial Block | Settings Catalog → Connectivity → BlockUsbSerial | true |
| Bluetooth Allow | `./Device/Vendor/MSFT/Policy/Config/Bluetooth/AllowBluetooth` | 1=Allow |
| Device Lock Timeout | `./Device/Vendor/MSFT/Policy/Config/DeviceLock` → MaxInactivityTimeDeviceLock | 900s (15 min classroom) |
| Windows Sandbox | Settings Catalog → Windows Sandbox → AllowWindowsSandbox | false |
| Remote Desktop | Settings Catalog → RemoteDesktopServices → AllowRemoteDesktopConnections | false |
| Print & Print Restrict | `./Device/Vendor/MSFT/Policy/Config/Printers` → PointAndPrint_Restrictions | Approved server only |
| AppLocker Enable | `./Device/Vendor/MSFT/AppLocker` → ApplicationLaunchRestrictions | Audit mode first, then enforce |
| PowerShell Logging | Settings Catalog → PowerShell → ScriptBlockLogging / Transcription | Enable for forensics |
| PowerShell Constrained | Settings Catalog → PowerShell → ConstrainedLanguageMode | Phase 2 for non-admin users |
| Local Admin Rename | `./Device/Vendor/MSFT/Policy/Config/LocalPoliciesSecurityOptions` → Accounts_RenameAdministratorAccount | Rename to non-obvious |
| Firewall mDNS/LLMNR | Settings Catalog → Windows Firewall → Custom rules | UDP 5353, 5355 for Smartboard discovery |