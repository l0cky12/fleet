# Intune Printer Lockdown for K-12 (verified against Microsoft + PaperCut)

Controls the policy family: "staff cannot add printers; only admins or PaperCut delivers them."
All settings verified against Microsoft Learn / KBs and PaperCut official docs. Re-verify exact
Settings Catalog picker names at intune.microsoft.com before proposing — names drift.

## The three levers (and what each actually does)

| Lever | Setting | Scope | What it stops |
|---|---|---|---|
| A. Hide the wizard | `Education/PreventAddingNewPrinters` = 1 | **User** | Removes "Add a printer" from Start menu + Control Panel Printers; blocks drag-into-Printers-folder. **Does NOT** block Add Hardware Wizard or third-party print apps. Existing queues untouched. |
| B. Admin-only driver install | `SecGuide` → "Limits print driver installation to administrators" (`RestrictDriverInstallationToAdministrators` = 1, **default since Aug 2021**) | Device | Standard users can't install a **new** driver via Point-and-Print from a server. |
| C. Enforce at print-job level | `Printers` → "Enable Device Control Printing Restrictions" (`EnableDeviceControl`/`EnableDeviceControlUser`) + "List of Approved USB-connected print devices" (`ApprovedUsbPrintDevices`) | Device (and/or User) | Blocks the print **job** unless destination is a corporate-network connection OR an allowlisted USB printer (VID/PID). Survives the staged-driver bypass below. |

Optional strict layer: **Point and Print Restrictions** → "Users can only point and print to these servers" = trusted server FQDN(s), elevation = "Do not show warning or elevation prompt".

## Critical gotcha: the staged-driver bypass

Even with A + B, a **standard user can re-create a print queue once the driver is already in the
Windows Driver Store** (MS driver docs: "After a driver package is in the driver store, a
standard user can install the driver"). Since PaperCut pre-stages drivers so standard users get
queues without UAC, a staff user can use that staged driver to add a queue to an arbitrary
destination with no elevation. **A and B alone do not stop this.** This is the main reason to add
lever C (Device Control) — it blocks at job time regardless of how the queue was made.

## PaperCut interaction (why locking down is usually free at NOMMA)

- PrintNightmare-era Windows default (Aug 2021+) makes standard users see a **UAC/credentials
  prompt** when a server-hosted queue needs a new driver.
- PaperCut **direct print queues and Mobility Print queues do NOT trigger the UAC prompt** — the
  queue types deployed in the PPD examples (`papercut:ipp://10.6.4.x/ipp/print`,
  `papercut:implicitclass://...`) are direct. So locking driver install to admins (B) does not
  break the normal PaperCut delivery path.
- Only if staff hit **server-hosted `\\printserver\queue`** connections would they need the UAC.
  Decide queue type before locking down.

## Trade-off: disabling `RestrictDriverInstallationToAdministrators` (=0)

- **Security (bad):** Microsoft MSRC explicitly says disabling "will expose your environment to the
  publicly known vulnerabilities in the Windows Print Spooler service" (CVE-2021-34527 / CVE-2021-34481,
  PrintNightmare, SYSTEM RCE). KB5005652: "There is no combination of mitigations that is
  equivalent to setting RestrictDriverInstallationToAdministrators to 1."
- **Operational (good):** Only way to let standard users connect to server-hosted queues without a
  UAC prompt, without granting local admin.
- **Verdict for NOMMA:** keep default =1; no need to disable because PaperCut uses direct/Mobility
  queues. If you ever must set =0, ALSO: P&P restrictions to only the trusted print server,
  Package Point-and-Print approved servers, and keep Security Prompts on. Never a bare =0.

## Recommended deploy order

1. Hide wizard (A, user scope) → pilot → broad. Zero disruption to PaperCut queues.
2. Device Control (C) → blocks the staged-driver bypass at job level. Pilot the PaperCut group
   first; confirm direct/Mobility queues read as corporate-network connection type.
3. Optional strict-only-PaperCut (P&P approved servers) if "only PaperCut queues" is required.

## Primary sources

- MS Learn Policy CSP - Education (`PreventAddingNewPrinters`)
- MS Learn Policy CSP - Printers (`EnableDeviceControl`, `ApprovedUsbPrintDevices`)
- Microsoft MSRC blog "Point and Print Default Behavior Change" (Aug 2021)
- KB5005652 (Point and Print default driver install behavior, CVE-2021-34481)
- KB5005010 (restricting driver install, CVE-2021-34527)
- MS driver docs: "Point and Print with Packages" (driver store / staged driver semantics)
- PaperCut Print Deploy: Troubleshooting, FAQs, Import server-hosted queues
