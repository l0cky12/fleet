---
name: brother-printer-fleet-management
description: "Use when managing Brother printer fleets (BRAdmin, certs)."
version: 1.0.0
---

# Brother Printer Fleet Management

## When to Use

A user asks about setting up BRAdmin, installing certificates on Brother printers, bulk-cert deployment, or fleet settings — the question mentions BRAdmin, Web Based Management, Brother printer TLS/HTTPS certs, or the Mass Deployment Tool.

## Use when

Managing Brother fleet printers: BRAdmin Professional 4 setup, certificate install via Web Based Management, ADCS cert enrollment for printers, bulk certificate deployment, fleet settings pushes.

## Investigate first

- Fleet scope: one site vs multiple. Single site → plain BRAdmin only; skip Master/Client/Azure Cloud Connection entirely.
- Subnet/VLAN layout decides whether discovery will find anything (see below).

## BRAdmin Professional 4 setup

- Windows only: Win 10/11 or Server 2016+ (64-bit); requires .NET Framework 4.8.
- Free download: Brother support Downloads → printer model page → expand **Management Tools** → BRAdmin Professional 4. Base management is free; licensing only for paid solution upgrades.
- Install on an always-on management PC.
- Discovery is broadcast → same subnet only. Printers on other VLANs/subnets: use unicast/IP-range search, and make sure SNMP (UDP 161/162) plus the printer web UI (80/443) are reachable from the management PC — otherwise discovery shows nothing.
- Assign printers static IPs + DNS before fleet management; DHCP-drifted addresses churn the device list.

## Per-device cert install via Web Based Management ("admin port")

1. `https://<printer>` → login. Default admin password is printed on the machine labeled `Pwd`; change it.
2. **Network > Security > Certificate** → **Import Certificate and Private Key**.
3. Select the .pfx, enter the cert-export password, Submit.
4. Bind it: **Network > Network > Protocol > HTTP Server Settings** (older models: **Network > Protocol**) → select the cert from the dropdown → Submit → reboot print server when prompted.

Pitfalls:
- One cert+key pair per printer — importing overwrites the previous pair.
- Factory reset deletes installed certs/keys — export them from WBM before any reset.
- Cert CN/SAN must match the DNS name browsed with; IP-only certs cause browser warnings.

## ADCS certificate for a printer (certreq route)

- Template: WebServer (or a clone). Subject CN = printer FQDN; SAN must include `dns=<printer FQDN>`.
- Request: `certreq -new printer.inf printer.req` → `certreq -submit -config "<CA>\<NAME>" printer.req printer.cer` → `certreq -accept printer.cer`.
- Export: `certutil -exportPFX -p <password> My <thumbprint> printer.pfx`.
- Push the CA root to the fleet BEFORE device certs (root-first ordering matters for trust).

## Bulk certificate push

Two equivalent routes; pick by preference:

1. **BRAdmin "Create and Manage Certificate Profiles"** (§7.14 of the BRAdmin manual): point a profile at a folder of .pfx files, set the device admin password, a days-remaining threshold, and a daily/weekly schedule. Runs as a *Manage Certificate* task.
2. **Mass Deployment Tool CLI** (free, no install; can link to BRAdmin's device list):
   ```
   settingcmd.exe managedevcertificate --inputdir <cert folder> --devcertpassword <pfx pw> --password <device admin pw> --result results.csv
   ```
   - `--listonly` previews what is deployed/near expiry without pushing.
   - `--addnewcertificate` pushes certs that are absent on a device.
   - `--emailresult` emails the results CSV.
   - Push the ADCS root to the fleet: `settingcmd.exe managecacertificate --inputdir <ca folder>` (CER/PEM/CRT/BIN).

Pitfall — matching is by **Common Name**: name each .pfx's CN after the printer's hostname or the push silently misses that device.

Results CSV per device: IP, Node Name, CN, Action Needed, old/new expiry date.

## Fleet settings (non-cert)

- **Mapply**: advanced deployment profile (password-protected CSV/ZIP) carrying per-device dynamic keywords (node name, IP, device password, per-device values); apply via **Send file** to selected devices.
- Copy one device's settings to many: **Back up settings** on the source → **Send file** to the targets.
