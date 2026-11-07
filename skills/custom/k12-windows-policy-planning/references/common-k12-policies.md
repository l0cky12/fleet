# Common K-12 Windows Policies — Settings Catalog Reference

Common policy settings for K-12 school Windows endpoints. Verify each against the Intune Settings Catalog before proposing — names and paths change.

## Browser: Google Chrome

| Setting | Intune Category | Typical K-12 Value | Notes |
|---------|----------------|--------------------|-------|
| ExtensionAllowlist | Chrome | Allow only curriculum-approved extensions | Start permissive, lock down later |
| ExtensionBlocklist | Chrome | Block all by default, allowlist specific | |
| URLBlocklist | Chrome | Block known unsafe categories | |
| URLAllowlist | Chrome | Allow school domains | |
| PasswordManagerEnabled | Chrome | False | Prevents saving passwords on shared-ish devices |
| IncognitoModeAvailability | Chrome | Disabled | |
| SafeBrowsingProtectionLevel | Chrome | Enhanced protection | |
| DefaultBrowserSettingEnabled | Chrome | True | |
| BrowserAddPersonEnabled | Chrome | False | Prevents teacher adding personal profiles |

## Browser: Microsoft Edge

Most settings mirror Chrome under `Administrative Templates/Microsoft Edge/`. Key differences:
- `SmartScreenEnabled` — Edge's own safe browsing
- `EdgeEnhanceImagesEnabled` — Disable to save bandwidth on school networks
- `UpdateDefault` — Lock update channel

## Security: Windows Defender / ATP

| Setting | Intune Category | Notes |
|---------|----------------|-------|
| Real-time protection | Defender | Always on |
| Cloud-delivered protection | Defender | Enabled |
| Sample submission | Defender | Send safe samples automatically |
| PUA Protection | Defender | Block |
| Attack Surface Reduction rules | Defender/ASR | Enable in audit mode first, then block |

## Security: BitLocker

| Setting | CSP / Category | Notes |
|---------|---------------|-------|
| Require device encryption | BitLocker/CSP | Already covered by CIS L1 typically |
| Recovery password backup to AAD | BitLocker/CSP | Critical for 1:1 devices |
| Require TPM startup PIN | BitLocker/CSP | Skip for 1:1 — adds user friction |
| Encryption method | BitLocker/CSP | XTS-AES 128 (CIS L1) or 256 |

## User Experience

| Setting | Category | Notes |
|---------|----------|-------|
| Lock screen timeout | Device Lock | 10-15 min for classroom (not 1 min) |
| Screen saver timeout | Device Lock | Same — don't lock mid-lesson |
| Power settings (sleep) | Power | Balances battery life vs. lesson flow |
| Windows Update active hours | Update | Set to after school hours |
| OneDrive KFM | OneDrive | Redirect Desktop/Docs/Pictures — critical for teacher device swaps |

## App Control

| Setting | Category | Notes |
|---------|----------|-------|
| AppLocker EXE rule | AppLocker | Allow Program Files + Windows + specific curriculum paths |
| WDAC (Windows Defender Application Control) | WDAC | Consider for Phase 2 — more complex to manage but stronger |
| SmartScreen for Store apps | Defender | Enable |
| Block untrusted fonts | Defender/ASR | Enable — mitigates font-based attacks |

## USB / Peripheral Control

| Setting | CSP | Notes |
|---------|-----|-------|
| Removable Storage Access | Policy CSP | Allow read/write for teachers |
| Block all USB except allowlist | Policy CSP | Too restrictive for teachers — skip |
| Bluetooth | Policy CSP | Allow (keyboards, mice, headsets) |
| Camera | Policy CSP | Allow (video calls, document cameras) |
| Microphone | Policy CSP | Allow (language labs, recordings) |

## Print Security

| Setting | CSP | Notes |
|---------|-----|-------|
| Point and Print restrictions | Printer CSP | Block untrusted print drivers |
| Printer driver approval | Printer CSP | Approve PaperCut drivers specifically |

## Windows Update

| Setting | Category | Notes |
|---------|----------|-------|
| Feature update deferral | Update Rings | 60-120 days (don't push major updates mid-semester) |
| Quality update deferral | Update Rings | 0-7 days |
| Update deadline period | Update Rings | 2-7 days |
| Automatic update behavior | Update Rings | Auto install at maintenance time, not during school hours |
| Remove access to "Pause updates" | Update Rings | Yes — teachers shouldn't block security updates |