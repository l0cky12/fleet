# PaperCut NG/MF + CUPS — Brother Printer Queue Setup

## When to use

Setting up a Brother printer queue on a PaperCut NG primary server that runs Linux with CUPS. Troubleshooting "unknown printer language" or print-job-rejected errors from PaperCut when the CUPS queue targets a Brother device.

## First check: where are you?

Before any CUPS or PaperCut command, verify the running host:

```bash
hostname
```

PaperCut on Linux is often on a dedicated print-server host, not the same box you SSH into for other admin. Run `hostname` at the top of any troubleshooting session. The Hermes/desktop machine is never the print server unless told otherwise.

## "On Demand User Creation" error

PaperCut rejects a print job when the submitting username does not exist in its local user database. Two fixes, one per context:

- **Username alias** — when the user exists by a different name (e.g. email-form vs. sAMAccountName): Options → User/Group Sync → Username Aliasing. Map the submitted name to the existing PaperCut user. No auto-creation needed.
- **On Demand User Creation** — when users come from an external directory and you want PaperCut to auto-import them on first print: Options → User/Group Sync → On Demand User Creation → Enable. Set the sync source (AD, LDAP, Google Directory) that provides the user attributes.

Prefer username aliasing when the user already exists. On Demand User Creation is for environments where users are not pre-provisioned.

## "Unknown printer language" error

PaperCut logs *"An unknown printer language was detected when user … printed on …"* when it cannot negotiate a print language (PDL) with the destination queue. **This is a CUPS queue problem, not a PaperCut configuration problem.** PaperCut's CUPS backend wraps the print job and sends it to the CUPS queue; if that queue has no usable driver for the printer model, CUPS returns the job with this error.

### Root causes (Brother printers)

1. **Deleted CUPS queue** — PaperCut's printer definition points at a queue that no longer exists in CUPS. Run `lpstat -t` on the print server to list active queues.
2. **Wrong driver / make-model** — CUPS queue used a vendor PPD that does not match the printer's actual PDL support. Brother printers typically support PCL6, BR-Script 3 (PostScript emulation), and IPP Everywhere. PaperCut's CUPS backend has best results with the **IPP Everywhere driver** (`-m everywhere`).
3. **Bad device URI** — ``papercut:ipp://<printer-ip>/ipp/print`` that points at the wrong IP, port, or path. Validate raw IPP reachability first (see below).

### Diagnosis

```bash
# On the PaperCut print server
lpstat -t                          # list every queue and its status
lpoptions -p <queue> -l            # show current driver/make-model
lpinfo -m | grep -i brother        # list installed Brother PPDs
```

Compare the listed driver against the actual printer model. If the driver string contains only a PPD filename rather than a known model, the driver is likely mismatched.

### Fix: recreate the queue

Two-step process. CUPS needs a real IPP probe to select the right driver, so build with raw IPP first, then swap the URI to PaperCut's backend:

```bash
# Step 1 — create with real IPP so CUPS can probe the printer's capabilities
sudo lpadmin -p 1201-Brother-8900-Printer -E \
  -v "ipp://10.6.5.143/ipp/print" -m everywhere

# Verify the queue works (send a test page)
lp -d 1201-Brother-8900-Printer /etc/nsswitch.conf

# Step 2 — swap device URI to PaperCut backend (same shape as working queues)
sudo lpadmin -p 1201-Brother-8900-Printer \
  -v "papercut:ipp://10.6.5.143/ipp/print"
```

`-m everywhere` selects the IPP Everywhere driver, which handles PCL6, PostScript, and PWG-Raster — PaperCut's Mobility Print uses IPP Everywhere on the client side, so using the same driver on the server avoids PDL translation mismatches.

### Pitfall: the ``papercut:`` URI scheme

PaperCut on Linux uses the custom `papercut:` URI scheme for its CUPS backend (``papercut:ipp://<printer-ip>/ipp/print``). CUPS **cannot** probe a printer or build a driver through that scheme. Always create the queue with a real `ipp://` URI first (Step 1), confirm it works, then swap to `papercut:ipp://` URI (Step 2). Deleting and recreating the queue directly with the `papercut:` URI will leave CUPS with no driver information and produce the "unknown printer language" error.

## When CUPS driver issues cannot be resolved

Brother's Linux printer drivers (vendor PPDs, even LPRng wrapper) have known compatibility issues with PaperCut's CUPS backend and Mobility Print — especially on newer Ubuntu/Debian CUPS stacks. If the `-m everywhere` path also fails (queues accept but produce garbled output, or Mobility Print clients see "driver unavailable"):

**Viable architecture shift:** Add a Windows Server as a **secondary print server** to the PaperCut NG installation. This is a supported PaperCut topology.

### Architecture

```
PaperCut NG (Linux, Primary)
  └── CUPS → existing Xerox queues (stable)
  └── Windows Server (Secondary)
        ├── Mobility Print → Chromebooks (IPP Everywhere, AirPrint via Bonjour)
        └── Print Deploy → Windows laptops (driver-based)
```

### Steps (high level)

1. Install the **PaperCut NG Secondary Server** role on the Windows Server, pointing it at the Linux Primary Server's database.
2. Install Brother drivers on the Windows Server (vendor's full driver package — PCL6 or BR-Script 3).
3. Create the Brother 8900 queue on the Windows Server through PaperCut's normal queue creation (no CUPS involved).
4. Enable **Mobility Print** on the Windows Server for Chromebook discovery (mDNS, the Windows service handles it natively).
5. Configure **Print Deploy** for Windows endpoints that need driver-specific queues (the same Windows Server hosts both services).

### Key PaperCut manual references

- Secondary server install: ``.../help/manuals/ng-mf/common/secondary/``
- Windows secondary server config: ``.../help/manuals/ng-mf/common/secondary-win-config-win/``
- Mobility Print system requirements: ``.../help/manuals/mobility-print/set-up/system-requirements/``
- Mobility Print with a Site Server (the Secondary Server in Mobility Print docs): ``.../mobility-print/set-up/configure/advanced-configuration/site-server-support/``
- Print Deploy system requirements: ``.../help/manuals/print-deploy/set-up/system-requirements/``
- Username aliasing: ``.../ng-mf/applicationserver/user-username-aliasing/``

PaperCut's manual URLs use the pattern ``https://www.papercut.com/help/manuals/<path>`` — prefix accordingly.

### When to switch vs. keep CUPS

| Factor | Stick with Linux CUPS | Add Windows Secondary Server |
|--------|----------------------|------------------------------|
| Existing stable queues | Xerox, HP (well-supported drivers) | — |
| Brother on CUPS | Only if `-m everywhere` works end-to-end | Recommended — avoids Brother CUPS driver pain |
| Chromebook Mobility Print | Works via CUPS + mDNS | Works — Windows service handles natively |
| Windows endpoint print | Works via Print Deploy if driver exists | Print Deploy can use Windows drivers (broader compatibility) |
| Maintenance | Single server | Two servers to maintain |

## Username aliasing (PaperCut UI)

Options → User/Group Sync → Username Aliasing → **Enable username aliasing**. After enabling, the User Details page shows a **Username alias** field. Sync or set aliases from the user directory — PaperCut matches submitted usernames against the alias when the primary name does not match.

## Firewall notes (secondary server)

- Mobility Print discovery (mDNS): UDP 5353.
- IPP traffic: TCP 631 (or custom ports).
- PaperCut secondary ↔ primary communication: TCP 9191–9193 (secondary server port, application server port, print provider communication).
- Print Deploy client ↔ server: TCP 9195.
