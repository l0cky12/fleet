# Google Workspace account states → SMTP 550 (email can't send OR receive)

Source-grounded from Google's own docs (fetched directly, 2026-08-20). Use when a
Workspace admin reports a user "can't send or receive email" and/or a bounce/
NDR showing **550**, including paraphrase terms like "reserved access",
"restricted", or "blocked".

## Key finding

**"Reserved access" is not a canonical Google Workspace term** — it appears in no
official page. It is an admin's/vendor's paraphrase, almost always of a
**suspended (disabled) user account** (account held but not deleted), or of **Gmail
service turned OFF** for the user/OU. Map the paraphrase to Google's real terms
below; do not treat the phrase as a real state.

## SMTP 550 → account condition (authoritative: "Gmail SMTP errors and codes")

`550` is a permanent failure (support.google.com/a/answer/3221692). The `.x.y.z`
part is the diagnostic:

| Code | Google's sentence | Meaning for this account |
|---|---|---|
| **550 5.2.1** | "account … is inactive" (→ DisabledUser) | account **disabled/suspended** (inbound) |
| **550 5.1.1** | "account … does not exist" | **deleted/renamed** address |
| **550 5.7.0** | "temporarily suspended due to **abuse**" | **outbound** blocked for spam |
| **550 5.7.1** | "policy prohibits the email" (`- gcdp`) | admin compliance/content rule |
| **550 5.4.5** | "Daily user sending limit exceeded" | quota, not a state problem |
| **530/535 5.7.x** | "Authentication required" / "password not accepted" | outbound auth fails (suspended credentials) |

Suffix distinguishes source: `- gsmtp` = Google SMTP; `- gcdp` = admin-created rule.

## Canonical account states (admin-console location + fix)

| State | Admin sees | Fix path |
|---|---|---|
| **Suspended (by admin)** | Users list status = "Suspended"; can't sign in | Directory → Users → ⋮ → **Restore user** |
| **Suspended (by Google, abuse)** | bounce mentions abuse | resolve cause, then Google Workspace support |
| **Deleted** | not in active Users list | Restore a recently deleted user (retention window) |
| **Gmail OFF (per OU)** | Gmail absent for that OU | Apps → Google Workspace → Gmail → **Service status** |
| **Archived User (AU)** | can't sign in; data held for Vault | Billing → Licenses / unarchive |
| **Unlicensed / no Gmail** | no active Workspace-with-Gmail license | Billing → Licenses |

## 3-step read-only diagnostic (pins it down in ~15 min)

1. **Directory → Users → open the account** — read status (Active / Suspended /
   Archived / absent). Absent = deleted.
2. **Apps → Google Workspace → Gmail → Service status** for the user's OU — Off
   alone explains *both* send+receive failure.
3. **Reporting → Email Log Search** both directions (24–30 days) and/or read the
   `mailer-daemon@googlemail.com` bounce for the exact `550 x.y.z`.

## Inference boundaries (do NOT assert without the tenant)

- Google documents "new email blocked" for suspended users but does **not**
  publish the literal inbound rejection string — likely surfaces as 5.2.1/5.1.1.
- Whether an Archived-User mailbox still accepts inbound delivery is not stated.
- The deleted-user retention/address-reservation window page is sign-in-gated.

## Sources

- Gmail SMTP errors and codes — https://support.google.com/a/answer/3726730
- About SMTP error messages — https://support.google.com/a/answer/3221692
- Suspend a user temporarily — https://support.google.com/a/answer/33312
- Control Gmail access for your org's users — https://support.google.com/a/answer/57919
- Rotate/restore: https://support.google.com/a/answer/1110339 (suspend) · /answer/33314 (delete) · /answer/1397578 (restore deleted)
- Fix bounced or rejected emails (p=DisabledUser) — https://support.google.com/mail/answer/6596
- Email Log Search — https://support.google.com/a/answer/2618874
- Archived User / VFE — https://support.google.com/a/answer/11412716 · /answer/11524030