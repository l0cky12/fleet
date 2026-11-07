# PaperCut Print Deploy Architecture for K-12 Intune Devices

Companion to `references/intune-printer-lockdown.md`. That file covers *blocking* unauthorised printers; this one covers the *positive* path — how printers actually get deployed to Intune-managed endpoints via PaperCut Print Deploy.

## Core principle: Intune's only job is the agent

```
Intune ──(Win32 app)──> Print Deploy Client (v1.10.x)   ← Intune stops here
PaperCut Server ── Print Deploy Admin Console ──> publish queues ──> assign to groups
Client check-in ──> agent pulls driver bundle + creates queue
```

**Intune does not deploy printers.** It deploys the Print Deploy Client. After that, all printer installation is handled by the Print Deploy infrastructure.

## Workflow: getting a printer from a Windows print server to an Intune device

### Prerequisites

- Print Deploy Client installed on endpoints (deployed as a Win32 app via Intune)
- Print Deploy server configured (part of PaperCut NG/MF, separate from the main Application Server)
- Printers are installed and shared on a Windows print server running the PaperCut Print Provider

### Step-by-step

#### 1. Open the Print Deploy Admin Console

Browse to `https://<papercut-server>/admin` → **Options** → **Print Deploy** (or the Print Deploy section if pinned in the nav).

#### 2. Import the queue

| Field | Value |
|---|---|
| Section | **Printers** tab |
| Action | Click **Add printer** |
| Source type | **Classic server-hosted queue** (your printer lives on a Windows print server) |
| Print server | Enter the Windows print server's hostname (the one running the PaperCut Print Provider) |
| Queue | Select the printer queue from the dropdown |
| Name | Friendly display name users will see |
| Driver | **Key step** — Print Deploy has its own driver library, separate from the Windows print server. If the driver isn't already in the library: **Manage printer drivers** → **Add driver** → upload the correct .inf or driver bundle → select it |
| Save | |

#### 3. Assign to a group

Select the saved printer → **Assignments** → pick a target:

- **Device group** (recommended for Intune-managed devices — printer follows the machine)
- **User group** (printer follows the user across devices)
- Optionally check **Set as default printer**

Click **Apply**. The printer is now published.

#### 4. Client picks it up

The Print Deploy Client polls the server every ~10 minutes (configurable via `config.xml`). On the next check-in:

1. Client downloads the driver bundle from the Print Deploy server
2. Creates the local print queue pointing at the correct server queue
3. Applies any defaults (duplex, trays, orientation)
4. If a previously-assigned queue is removed from the group, the client removes it

**Force a refresh on a test device:**
```batch
net stop "Print Deploy Client" && net start "Print Deploy Client"
```
Or restart via Services.msc.

## Driver library management

Print Deploy maintains its own driver library. When you import a server-hosted queue, Print Deploy attempts to pull the driver from the Windows print server automatically, but it's safer to upload the driver explicitly in **Manage printer drivers**:

- Supports x64 and ARM64 drivers (driver per architecture)
- Drivers are versioned — pushing a new version updates all clients on next check-in
- A single driver can serve multiple printer models if the .inf supports it

**Avoid using the same queue from Intune scripts.** This is the antipattern. Do not package `Add-Printer -ConnectionName \\printserver\Queue` as a Win32 app — it bypasses PaperCut accounting, breaks re-provisioning, and has no driver management.

## Secondary Print Provider / failover

When you have a primary + secondary Print Provider server (both running PaperCut Print Provider and synced via print cloner):

- **Import the printer ONCE** into Print Deploy. Which server you point at for the import doesn't matter.
- **Multi-target queue** (Print Deploy v1.10+): In the printer properties under **Queue options**, add the secondary server's path as a fallback. The client tries the primary first, falls back to the secondary if unreachable.
- **Alternative:** Import the same printer twice under different names (e.g. "Library MFP" and "Library MFP - Backup") and assign both to the same group. Users see two queues but have a fallback.
- The Print Deploy server is the single point of truth for assignments; both providers serve print jobs once queues exist.

## Relationship to Intune printer lockdown

These two policies work together:

| Policy | What it does | Reference |
|---|---|---|
| `Education/PreventAddingNewPrinters` = 1 | Hides the "Add Printer" wizard — staff can't manually browse and add queues | `intune-printer-lockdown.md` lever A |
| `EnableDeviceControl` + `ApprovedUsbPrintDevices` | Blocks print jobs to non-approved destinations at job time | `intune-printer-lockdown.md` lever C |
| **Print Deploy assignment** | The ONLY sanctioned path for printer installation | This file |

Lockdown + Print Deploy = staff cannot add printers manually, but the ones assigned via Print Deploy work silently. No script, no UAC prompt, no manual driver install by the user.

## Verification checklist

After publishing a printer in Print Deploy:

- [ ] Print Deploy Admin Console shows "1 client(s) deployed" or similar count
- [ ] On an endpoint: open **Printers & scanners** in Settings — the queue should appear
- [ ] Print a test page successfully
- [ ] Verify the queue path (`\printserver\queue`, not a local port or IPP direct)
- [ ] Check `C:\ProgramData\PaperCut\Print Deploy Client\logs\` for any sync errors
- [ ] If secondary server: disconnect the primary, verify the client can still print via the fallback

## Primary sources

- PaperCut Help: `/help/manuals/print-deploy/set-up/import-printers/import-server-hosted-queues/`
- PaperCut Help: `/help/manuals/print-deploy/roll-out-the-client/with-mdm/deploy-intune/`
- PaperCut Help: `/help/manuals/print-deploy/overview/what-to-use-when/`