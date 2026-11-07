---
name: k12-windows-policy-planning
description: Plan Windows endpoint policies (Intune/GPO) for K-12 school environments — teacher/student baselines, browser lockdown, phased rollout, with thorough requirements elicitation first.
version: 1.4.0
author: Hermes
license: MIT
platforms: [linux, macos, windows]
triggers:
  - "plan Windows 11 policy"
  - "Intune policy for teachers"
  - "K-12 endpoint policy"
  - "Windows security baseline for school"
  - "browser policy Chrome Edge K-12"
  - "Entra ID 2FA"
  - "VS Code extension blocked by org"
  - "Cursor extension not approved"
  - "Entra ID extension policy"
  - "extension allowlist Intune"
  - "SMS retirement"
  - "MFA authentication methods"
  - "Let's try something else"
  - "Another sign-in method is required"
  - "Global Admin MFA error"
  - "dsregcmd status"
  - "WAM error"
  - "0x80070520"
  - "Web Account Manager"
  - "Primary Refresh Token"
  - "PRT Azure AD"
  - "Another sign-in method is required"
  - "sign in method required Global Admin"
---

# K-12 Windows Policy Planning

Plan Windows endpoint policies for K-12 school environments. This skill covers the full lifecycle: **requirements elicitation → three-pillar decomposition → CSP verification → phased rollout**.

## User Preference (Critical)

This user wants to be **thoroughly grilled with detailed clarifying questions** before any output is produced. Do not shortcut the elicitation phase. Ask every question that matters — the user will say "please, don't hold back." Depth first in requirements, then concise output. If you're unsure whether to ask something, ask it.

**Exception — user provides all context upfront:** If the user's first message already covers every domain in the elicitation table below (device profile, user base, admin rights, authentication, software model, USB/peripherals, browser, existing posture, compliance, printing, rollout, Intune maturity) AND they include an export ZIP or existing policy details, **skip the grilling phase entirely**. Proceed directly to Phase 1 (Existing Policy Audit). The user has already given you everything they want you to know — asking redundant questions wastes their time and signals you weren't listening.

## Deliverable Output

When this user asks for policy documentation, save it to their **Obsidian vault** under `/home/liam/My Vault/hermes/`. Create a subfolder per topic (e.g. `Teacher-Intune-Policy/`) and split large documents into multiple numbered files (`01-Policy-Overview.md`, `02-Browser-Policy.md`, etc.). Each file should be self-contained with Obsidian-compatible Markdown (no HTML tables — use labeled lists or bullet groups instead).

## Workflow

### Phase 0: Requirements Elicitation — Grill Thoroughly

Before writing any policy plan, ask detailed questions covering these domains:

| Domain | What to ask about |
|--------|-------------------|
| **Device profile** | Form factor (laptop/desktop), 1:1 or shared/cart, take-home or classroom-only |
| **User base** | Teachers only, students, or both? Different grades = different needs |
| **Admin rights** | Local admin or standard user? |
| **Authentication** | Windows Hello, SMS 2FA, smart cards, password-only? |
| **Software model** | IT pushes everything or users self-install? |
| **USB/peripherals** | USB drives allowed? Smartboards/projectors? |
| **Browser primary** | Chrome vs Edge vs both? Google Workspace or M365? |
| **Existing posture** | CIS benchmarks applied? Existing Intune profiles? Mature tenant or greenfield? |
| **Compliance frameworks** | CIS, NIST, MS Security Baselines, or common-sense K-12? |
| **Printing** | PaperCut, Universal Print, or handled separately? |
| **Rollout** | Pilot → broad? How many in pilot, how long between phases? |
| **Intune maturity** | Can export existing policies? PowerShell available? |

Load `references/elicitation-questions.md` for the full structured question set.

### Phase 1: Existing Policy Audit

Before writing new policy, **audit what's already deployed**. The user may have a mature tenant with CIS L1, BitLocker, Defender, and dozens of Settings Catalog policies already applied. Writing a plan that ignores these wastes effort and creates conflicts.

1. If the user sent an export ZIP (from `Export-IntunePolicies.ps1` or built-in Intune export), extract it and read every `_Policy-Index.json` to catalog what's already configured.
2. For each category (Settings Catalog, Device Configurations, Compliance, Enrollment, Autopilot, PowerShell Scripts), note what's already applied and what the settings cover.
3. Build a **"Already Applied" table** mapping existing policies to your planned new ones — this identifies what you can skip, what needs override, and what's completely missing.
4. Flag any existing policy that conflicts with your planned Phase 1 settings (e.g., CIS L1 may set a 1-min lock timeout that you need to override for teachers).
5. Use this audit to structure your recommendations: "Your existing [PolicyName] covers X, Y, Z. This plan adds A, B, C on top."

### Phase 1.5: Three-Pillar Decomposition

Organize every policy into exactly three groups:

#### 1. Browser Policy (Chrome & Edge)
- Extension allowlist/blocklist
- URL blocking / forced URLs
- Password manager disable
- Safe Browsing enforcement
- Incognito mode disable
- Startup pages / forced bookmarks for school apps
- Update policy
- Certificate management
- For Google Workspace schools: Chrome is primary, mirror same settings to Edge

#### 2. User Policy
- Sign-in options (Windows Hello enforcement)
- Credential Guard
- OneDrive Known Folder Move
- Email/calendar sync
- Clipboard history
- Language/accessibility
- Power settings (not too aggressive — don't lock in middle of lesson)
- Browser settings that follow the user

#### 3. Computer Policy
- BitLocker (gaps vs. CIS L1 for mobile devices)
- Windows Defender / ATP
- Firewall rules
- Windows Update rings
- Local account management
- Lock screen timeout (classroom-appropriate — not too fast, not too slow)
- USB device control (allow USB but block unauthorized device classes)
- AppLocker / WDAC (since no unapproved EXEs needed)
- Bluetooth, Windows Sandbox, Remote Desktop
- Network protection
- Printer driver restrictions

### Phase 2: CSP Verification

For every proposed setting, verify it exists in Microsoft Intune **before** including it in the plan:

1. Check the **Intune Settings Catalog** (preferred — searchable at `https://intune.microsoft.com` → Devices → Configuration profiles → Create → Settings catalog)
2. Check **Administrative Templates** for legacy policy CSPs
3. Document the exact **CSP path** or **Settings Catalog name** for each setting

**Do NOT propose registry-only or GPO-only settings** unless the user explicitly has on-prem AD+GPO alongside Intune.

### Phase 3: Document Every Setting

For each setting in the plan, include:
- **Policy name** (as it appears in Intune)
- **CSP / Category path**
- **Security rationale** (why this matters for a K-12 school)
- **User impact** (what the teacher/student will experience — popups? invisible? will it break a workflow?)
- **Risk of NOT setting it**
- **Phase recommendation** (pilot vs. broad)
- **Existing coverage** — reference the user's existing policy from the Phase 1 audit (e.g., "Your existing 'WIN - All Devices - BitLocker' covers this — verify the rotation setting")

After individual settings, include a **Rollout Summary Table** at the end of each section:

```
| Setting | Phase | CSP / Settings Catalog Path |
|---------|-------|---------------------------|
| Safe Browsing | 1 | Chrome → SafeBrowsingProtectionLevel |
| Extension Allowlist | 1 | Chrome → ExtensionInstallAllowlist |
```

This gives the user a single reference they can take straight to Intune.

### Phase 4: Switch Policy Call-Outs

For toggle/boolean settings with meaningful trade-offs, add a dedicated note:

> **Setting: [name]**
> **Controls:** [what it does]
> **Why enable:** [security rationale]
> **What breaks:** [user impact if enabled]
> **Recommendation:** Enable in Phase 2 (broad) / Enable in Phase 1 (pilot)

Follow "start broad, lock down later" — Phase 1 is permissive but secure, Phase 2 tightens.

### Phase 5: Phased Rollout Plan

Structure as:
- **Phase 1 — Pilot** (e.g. 10 users, 1 week): core security only, minimize teacher disruption
- **Phase 2 — Broad** (all users, after pilot review): progressive lockdown based on pilot feedback
- **Rollback plan** for each setting (how to undo if it breaks a classroom)

## Companion Tool

The script `Export-IntunePolicies.ps1` (in the `NOMMA-SCRIPTS` repo) exports existing Intune config profiles and compliance policies to JSON for review. Ask the user to run it before planning so you can see what's already configured.

**Location:** `powershell/Microsoft-Intune/Export-IntunePolicies.ps1`  
**Repo:** https://github.com/l0cky12/NOMMA-SCRIPTS

Usage on the user's Windows machine:
```powershell
# Via the .bat launcher (double-click, handles execution policy):
.\Export-IntunePolicies.bat

# Or directly from PowerShell:
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\Export-IntunePolicies.ps1 -DisableWAM -Clipboard
# Then paste the JSON into this chat
```

**Technical note — why Invoke-MgGraphRequest instead of beta cmdlets:**
The script uses `Invoke-MgGraphRequest` (REST API) rather than the `Microsoft.Graph.Beta` PowerShell cmdlets (`Get-MgDeviceManagementConfigurationPolicy`). This is deliberate — the beta cmdlets are not present in all versions of the Microsoft.Graph.Beta module, causing inconsistent "cmdlet not recognized" errors. `Invoke-MgGraphRequest` ships with `Microsoft.Graph.Authentication` (always available after `Connect-MgGraph`) and calls the Graph REST API directly, which is version-stable. Use this pattern for any other Intune Graph API automation in this environment.

**PowerShell-on-Windows pitfalls** (see `references/powershell-on-windows-pitfalls.md`):
- CRLF line endings are required — LF-only files will throw parser errors
- Execution policy blocks unsigned scripts — provide a `.bat` launcher
- WAM login must be disabled explicitly via `-DisableWAM`
- Custom ClientId support needed for non-default Azure AD apps

**NOMMA-SCRIPTS repo conventions:** see `references/nomma-scripts-conventions.md` for folder structure and git workflow.

## References

- `references/elicitation-questions.md` — Full structured question set for Phase 0
- `references/common-k12-policies.md` — Common Windows policies for K-12 environments
- `references/nomma-scripts-conventions.md` — NOMMA-SCRIPTS repo folder structure and git workflow
- `references/teacher-policy-csp-paths.md` — CSP paths for Chrome, Edge, user policy, and computer policy settings (verified against Intune Settings Catalog)
- `references/powershell-on-windows-pitfalls.md` — PowerShell-on-Windows gotchas (CRLF, execution policy, Invoke-MgGraphRequest, pagination, encoding)
- `references/entra-id-authentication-methods.md` — Entra ID 2FA/SMS MFA retirement options, available authentication methods, and K-12 migration path
- `references/vscode-cursor-extension-policy.md` — VS Code/Cursor extension allowlisting via Entra ID org policies; registry path, Intune Settings Catalog, Proactive Remediation scripts, and the account-vs-device distinction
- `references/action1-update-rings.md` — Dual-cadence Action1 update ring architecture (security vs regular updates, ring timing, 80% gates, exclusion for drivers/feature updates). Use when planning an Action1-based patch rollout rather than Intune Windows Update rings.
- `references/intune-power-sleep-settings.md` — Exact Intune Settings Catalog Power setting names, Policy CSP mapping, where display-off/hibernate actually live (Administrative Templates), seconds quick-reference, and recommended teacher-fleet power values
- `references/intune-printer-lockdown.md` — Block staff from adding printers via Intune: `Education/PreventAddingNewPrinters`, `RestrictDriverInstallationToAdministrators` (default=1 since Aug 2021 = admin-only driver install), Device Control Printing Restrictions, the staged-driver bypass (standard user can re-add a queue once a driver is in the Driver Store), and the PrintNightmare trade-off of disabling the driver-install restriction. PaperCut direct/Mobility queues vs. server-hosted queues and UAC behavior.
- `references/applocker-publisher-and-block-diagnostics.md` — AppLocker publisher-rule matching (exact cert subject; one rule per cert; Adobe's three cert variants), the "blocked by administrator" toast that lets the app run (blocked file was a helper, not the main exe), event IDs 8002/8003/8004/8038/8028/8029, and the PowerShell verification commands. Use `scripts/derive-applocker-publisher-rules.ps1` to generate the exact rule XML for the certs actually installed on a machine.

## Pitfalls

- **Display-off / hibernate are NOT in the Power category** — When building a power profile, "Turn off the display" and "Specify the system hibernate timeout" live under **Administrative Templates → System → Power Management** (Video and Display Settings / Sleep Settings), not the native Power category. Only the sleep timeouts, lid/power/sleep-button actions, hybrid sleep, Energy Saver threshold, and Allow Hibernate are in the Power category. See `references/intune-power-sleep-settings.md`.

- **Check for attached ZIP before asking for export** — The user may send the Intune export ZIP as a file attachment (Matrix document drop, file upload, etc.) before you even ask. Check the current conversation for file attachments named `*Intune*Export*.zip` or similar before asking them to run the export script. If it's already there, extract it immediately.<br>- **Assume nothing about existing config** — Always ask the user to export existing Intune policies before planning. They may already have CIS L1, BitLocker, or Defender policies applied. Then **audit the export** — catalog existing policies and note what overlaps with your plan.
- **Existing policy audit is not optional** — If the user sends an export ZIP, extract it, read every `_Policy-Index.json`, and build an "Already Applied" table. Your plan must sit on top of what's already there, not duplicate or conflict with it.
- **Google Workspace vs M365 matters** — A Google Workspace school needs Chrome policies first, Edge second. An M365 school is the reverse. Don't guess.
- **Teacher != Student** — Teachers need more freedom (USB, printing, software). Student policies are much stricter. Never conflate them.
- **Smartboards/projectors are common** — Screen timeout and power settings need to be classroom-friendly. A 1-minute lock screen will disrupt lessons constantly.
- **"Start broad, lock down later"** — Phase 1 should err on the side of not breaking workflows. Add restrictions in Phase 2 after pilot feedback.
- **CSP path accuracy** — Intune Settings Catalog names change. Always verify the exact policy name at `https://intune.microsoft.com` before including it in a plan.
- **No unapproved EXEs** — If the user says teachers don't need unapproved executables, AppLocker or WDAC is a strong candidate. But test in pilot first — curriculum software sometimes installs unsigned drivers or helpers.
- **Windows Hello PIN + SMS 2FA** — This auth model means some password-related policies (minimum password length, password complexity) may not apply. Ask about the auth stack before planning credential policies.
- **Split large plans into multiple files** — When the user wants output saved to Obsidian/repo, split into 4 files: Overview, Browser, User, Computer. Each gets a rollout summary table at the end. Keeps the plan scannable and avoids one massive file.
- **Switch policy call-outs go inline** — For toggle/boolean settings with real trade-offs, embed a structured call-out directly in the setting's section (`Controls:/Why enable:/What breaks:/Recommendation:`), not in a separate appendix. The reader needs it RIGHT THERE next to the setting description.
- **"Prevent adding printers" alone does NOT stop printer creep** — `Education/PreventAddingNewPrinters` only hides the wizard; it doesn't block the Add Hardware Wizard or third-party apps, and once a driver is staged in the Windows Driver Store a standard user can re-add a queue to an arbitrary destination without elevation. For "staff can't add printers / only PaperCut delivers," pair the wizard-hide with **Device Control Printing Restrictions** (`EnableDeviceControl` + `ApprovedUsbPrintDevices`), which blocks at print-job time. See `references/intune-printer-lockdown.md`.
- **AppLocker publisher rules match the certificate subject EXACTLY — one rule per cert** — A single "allow all Adobe" publisher rule covers only binaries signed under that one cert; Adobe ships binaries signed under three certs (OV `O=ADOBE INC., L=SAN JOSE, S=CA, C=US`, an EV cert with `CN=`/`SERIALNUMBER=`/OIDs, and a legacy `Adobe Systems Incorporated` cert that canonicalizes as `O=ADOBE SYSTEMS INCORPORATED, L=SAN JOSE, S=CALIFORNIA, C=US`). Uncovered binaries → implicit deny when no `%PROGRAMFILES%` default allow exists. The "blocked by your administrator" toast that still lets the app run means the BLOCKED file was a helper component (updater/AGS/DLL), not the main exe — AppLocker blocks in the kernel at process creation, so a truly blocked main exe never opens. Diagnose from event 8004, never from the dialog. Never hand-type cert strings from docs — derive the canonical publishers from a real install (`scripts/derive-applocker-publisher-rules.ps1`) and only add publishers missing from the existing policy. See `references/applocker-publisher-and-block-diagnostics.md`.
- **Bag the "disable the driver-install restriction to make PaperCut work" shortcut** — Since Aug 2021 Windows defaults `RestrictDriverInstallationToAdministrators` to 1 (admin-only driver install). Disabling it (=0) reopens PrintNightmare-class spooler RCE risk (Microsoft: "no combination of mitigations is equivalent to setting it to 1"). PaperCut **direct and Mobility Print queues don't trigger the UAC prompt**, so you usually don't need to disable it at all. Before proposing a registry flip to 0, confirm the queue type; if truly needed, pair it with Point-and-Print restrictions to the trusted server + security prompts kept on.