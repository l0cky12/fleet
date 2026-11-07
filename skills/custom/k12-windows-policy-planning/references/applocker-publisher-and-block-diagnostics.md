# AppLocker publisher rules & "blocked by administrator" toast diagnosis

## Publisher matching semantics

- A `FilePublisherCondition` `PublisherName` must match the certificate subject **exactly** as AppLocker canonicalizes it. `*` is a wildcard only when used **alone**; `M*` matches the literal publisher string `M*` (Microsoft Learn: "Understanding the publisher rule condition").
- **One certificate = one rule.** When a vendor signs with multiple certs, an "allow all <vendor> products" policy needs one rule per certificate subject. A single publisher rule silently misses every binary signed under the other certs.
- Adobe signs with (at least) three certs — all three rules exist in real production policies and match crt.sh subjects:
  - OV cert: `O=ADOBE INC., L=SAN JOSE, S=CA, C=US`
  - EV cert (Creative Cloud / AAM components): `CN=ADOBE INC., OU=ADOBE INC., O=ADOBE INC., L=SAN JOSE, S=CA, C=US, SERIALNUMBER=2748129, OID.2.5.4.15=PRIVATE ORGANIZATION, OID.1.3.6.1.4.1.311.60.2.1.2=DELAWARE, OID.1.3.6.1.4.1.311.60.2.1.3=US`
  - Legacy cert (Reader, AGS, updaters): documented subject is `CN=Adobe Systems Incorporated, ...`, but the AppLocker-canonical string (`Get-AppLockerFileInformation` output) commonly comes back as `O=ADOBE SYSTEMS INCORPORATED, L=SAN JOSE, S=CALIFORNIA, C=US` — a real cadet-policy fix added exactly this rule.
- **These cert strings are illustrative, not authoritative for your fleet.** A machine may carry a different cert variant (the machine scanned for this reference had the OV + legacy certs and NO EV cert). Never hand-type from a documentation list: derive the exact canonical strings from the real install with `scripts/derive-applocker-publisher-rules.ps1`, which also dedupes against your existing policy XML so you only add rules for missing certs. The first printed block may duplicate a rule you already have — add only the NEW publishers.
- Wizard-generated rule names start **"Signed by <PublisherName>"** — in community policies that is a trustworthy fingerprint of the exact string AppLocker derived from a real binary. Hand-typed strings are the usual failure, but a correct-looking short string can still miss EV/legacy cert variants.

## Toast symptom: "This app is blocked by your administrator" but the app still runs

- The toast is **notification-only**. AppLocker enforcement happens in the kernel (`appid.sys`) at process creation; a blocked file never starts, and clicking Close merely dismisses the toast.
- Therefore if the main app still opens, the blocked file was **NOT the main executable** — it was a helper (updater, broker service, AGS, or a DLL when the DLL collection is enabled). Diagnose from the event log, never from the dialog.
- Do not assume audit mode from the toast alone: an enforced block of a secondary component produces the identical dialog.

## Event-log diagnosis

| Event | Meaning |
|---|---|
| 8002 | EXE/DLL allowed |
| 8003 | would have been blocked (audit-only mode) |
| **8004** | EXE/DLL **enforced block** — the one to watch |
| 8038 | publisher info (Subject / Issuer) — captures the exact DN |
| 8028/8029 | Config CI / WDAC blocks — disambiguates an AppLocker toast from a WDAC audit-mode toast when both policies are deployed |

```powershell
# Exact publisher string AppLocker matches against, from the real binary:
(Get-AppLockerFileInformation -Path "C:\Program Files\Adobe\Adobe Photoshop 2024\Photoshop.exe").Publisher
# Raw certificate subject cross-check:
(Get-AuthenticodeSignature "C:\...\file.exe").SignerCertificate.Subject
# What was actually blocked (reproduce the launch first):
Get-WinEvent -LogName "Microsoft-Windows-AppLocker/EXE and DLL" |
  Where-Object { $_.Id -in 8002,8003,8004 -and $_.Message -match 'Adobe' } |
  Format-List TimeCreated, Id, Message
# Effective policy on the machine:
Get-AppLockerPolicy -Effective -Xml
```

Interpretation: 8004 naming the main exe → its cert subject is not covered (fix the rule for that cert). 8004 naming a helper while the main app launches → add the missing publisher rule (or the DLL collection is denying load), not a change to the main rule. Only 8003 → the collection is in audit mode, flip `EnforcementMode="Enabled"`.

## Deployment notes (Intune / GPO)

- Intune AppLocker policies **replace** on deployment (unlike GPO, which merges) — ship the full corrected XML through the same policy. Same for a GPO **Import policy...** on the rule collection: a partial file silently drops every rule not in it.
- **Do not export the redeploy file from the secpol.msc / GPMC Export action** — that exports only the LOCAL policy, missing GPO/Intune rules. Build the deploy file from the effective policy instead: `Get-AppLockerPolicy -Effective -Xml | Out-File policy.xml` after applying your new rule locally, or start from your existing full XML and paste the new rule block in. Diff the resulting file against the original before pushing (one added rule, zero removed is the pass state).
- GUI rule-creation (secpol.msc → AppLocker → <collection> → Create New Rule → browse to a real file signed by the cert, sliders to Any) is a valid way to generate the rule locally without touching XML; then export effective XML and push through GPO/Intune. Never type the publisher in the wizard — browse, always.
- Local test: `Set-AppLockerPolicy -XmlPolicy \path\policy.xml` applies immediately, no reboot; the local rule remains harmless alongside the managed policy.
- Pilot first: success = app opens with no toast AND zero 8004 events for the vendor's files; a deliberate test-block of an unapproved app still toasts AND the app never starts (proves enforcement is live).
