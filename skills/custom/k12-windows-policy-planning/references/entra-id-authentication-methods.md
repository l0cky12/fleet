# Entra ID Authentication Methods — K-12 Reference

**Context:** Microsoft is phasing out SMS-based phone MFA and voice call authentication. K-12 tenants need to migrate to alternative methods. This reference covers the available options, their trade-offs, and recommended migration paths for school environments.

---

## Current Status (2026)

- **SMS/voice as MFA:** Still available in existing tenants but Microsoft is actively pushing migration to the Authentication Methods policy
- **New tenants:** SMS/voice may be disabled by default in many regions
- **Full retirement:** No firm published date, but the messaging is "move now" — Microsoft's Authentication Methods migration guide is live in the Entra admin center
- **Migration path:** Legacy MFA policy → Authentication Methods policy (via the migration wizard or manual migration)

---

## Available Authentication Methods (from Entra ID docs)

| Method | Phishing-Resistant? | MFA | SSPR | Notes |
|--------|--------------------|-----|------|-------|
| Microsoft Authenticator push notifications | No | Yes | Yes | **Best drop-in for SMS** — tap Approve on phone. Support number matching. |
| Microsoft Authenticator (passwordless/passkey) | Yes | Yes | No | Stronger but requires enrollment change. |
| FIDO2 security keys (hardware) | Yes | Yes | No | Overhead: lost keys, replacements, cost (~$25-50 each). |
| Passkeys (synced in Authenticator) | Yes | Yes | No | Newer option. Cross-platform sync. |
| Certificate-based authentication (CBA) | Yes | Yes | No | Device/user certs. Leverages existing PKI (Root + Issuing CA). |
| Windows Hello for Business | Yes | Yes | No | Already deployed — PIN + biometric. Can serve as step-up MFA. |
| Temporary Access Pass (TAP) | Yes | Yes | No | Time-limited passcode. Good for enrollment/initial setup. |
| Software OATH tokens (TOTP) | No | Yes | Yes | Codes from Google Authenticator, Authy, etc. Closest UX to SMS codes. |
| Hardware OATH tokens (preview) | No | Yes | Yes | Physical token with rotating code. RSA SecurID-style. |
| Voice call | No | Yes | Yes | Same deprecation path as SMS — don't build a plan around this. |
| Email OTP | No | SSPR only | Yes | Guest user sign-in + SSPR only. Not for primary MFA. |

---

## Recommended Migration Path for K-12 Schools

### Phase 1 — Enable alongside SMS (no disruption)

1. **Enable Microsoft Authenticator push notifications** in the Authentication Methods policy (alongside existing SMS)
2. **Configure number matching** — user sees a number on screen, types it into the app. Defeats MFA fatigue attacks.
3. **Communicate to staff** — "Install Microsoft Authenticator on your phone. You'll use it instead of SMS codes."
4. **Run a pilot** with 5-10 teachers to validate the flow

### Phase 2 — Migrate

1. **Set a target date** (e.g., end of semester) to disable SMS for MFA
2. **Enable Microsoft Authenticator passwordless** (passkeys) as an option for early adopters
3. **Keep Voice call** as a fallback for specific edge cases (new hire onboarding, lost phone — but only until it's also deprecated)
4. **Run a registration campaign** — force users to re-register MFA methods via `https://aka.ms/mfasetup`

### Phase 3 — Future-proof

1. **Evaluate passkeys (FIDO2)** — Microsoft's long-term direction. Consider for IT staff first, then teachers.
2. **Certificate-based authentication** — You already have a PKI (Root CA + Issuing CA deployed via Intune). CBA is the strongest option for device-trusted auth.
3. **Windows Hello for Business** — Already deployed. Can be configured as a step-up MFA credential.

---

## Troubleshooting: "Let's try something else — Another sign-in method is required"

This error appears when a user is **elevated to a privileged role** (Global Admin, etc.) or hits a **Conditional Access policy** requiring stronger auth, but their current session can't satisfy it.

### Common Causes

| Cause | Why it happens |
|-------|---------------|
| **Stale browser session** | User was signed in *before* the role was assigned. The cached token doesn't include the new auth requirement. |
| **MFA registered but not for this method** | User has SMS or TOTP, but the policy requires Microsoft Authenticator push or a phishing-resistant method. |
| **Windows Hello PIN not set up** | On an Entra ID joined device, the browser may expect device-level auth (WHfB) as the step-up method. |
| **Conditional Access Authentication Strength** | A policy requires a specific authentication strength (e.g. "Phishing-resistant MFA") that the user hasn't enrolled in. |
| **Session cookie from before role change** | The Entra ID session token was issued before the Global Admin role was assigned and doesn't include the required claim. |

### dsregcmd /status Diagnostics

When browser-side fixes don't work, run **`dsregcmd /status`** as Admin on the user's Entra ID joined Windows machine. This is the definitive diagnostic tool for device-level auth issues.

**Key fields to check:**

| Field | Healthy | Broken | Meaning |
|-------|---------|--------|---------|
| `AzureAdJoined` | YES | NO | Device is Entra joined |
| `WamDefaultSet` | SUCCESS | ERROR (0x80070520) | **Web Account Manager is broken** — root cause of most "Let's try something else" errors |
| `AzureAdPrt` | YES | NO | No Primary Refresh Token — no SSO session exists |
| `NgcSet` | YES | NO | Windows Hello not provisioned on this device |
| `IsUserAzureAD` | YES | NO | Currently signed-in user is NOT an Azure AD user |

**Error 0x80070520** means *"A specified logon session does not exist. It may already have been terminated."* — WAM is in a bad state and cannot issue tokens.

### WAM Cache Fix

If `WamDefaultSet` shows ERROR or `AzureAdPrt` is NO, the WAM token cache is likely corrupted:

```powershell
# Run as Administrator — clear AAD BrokerPlugin token cache
Remove-Item -Recurse -Force "$env:LOCALAPPDATA\Packages\Microsoft.AAD.BrokerPlugin_cw5n1h2txyewy\AC\*" -ErrorAction SilentlyContinue
```

Then **sign out of Windows fully** and sign back in to regenerate the WAM token cache.

### Fix Steps (in order)

**1. Run dsregcmd /status** first to confirm the issue — check WamDefaultSet, AzureAdPrt, and NgcSet.

**2. Fix WAM cache** (run as Admin):
   ```powershell
   Remove-Item -Recurse -Force "$env:LOCALAPPDATA\Packages\Microsoft.AAD.BrokerPlugin_cw5n1h2txyewy\AC\*" -ErrorAction SilentlyContinue
   ```

**3. Sign out of Windows fully** (not lock/unlock) and sign back in — this forces a fresh PRT generation.

**4. Wait up to 4 hours** — From [Microsoft Learn on Entra joined device local admin assignment](https://learn.microsoft.com/en-us/entra/identity/devices/assign-local-admin): privilege elevation takes effect when BOTH happen: (a) up to 4 hours for a new PRT to issue with the proper claims, and (b) user signs out and signs back in.

**5. Use InPrivate / Incognito** — Ctrl+Shift+N in Edge or Chrome. Sign in fresh. This bypasses stale session cookies.

**6. Set up Windows Hello PIN** (Entra ID joined devices):
   - Settings → Accounts → Sign-in options → **Windows Hello PIN** → Set it up
   - This satisfies device-level MFA natively and avoids the browser prompt entirely.

**7. Clear Microsoft auth cache**:
   - Edge: `edge://settings/privacy` → Clear browsing data → **Passwords and sign-in data** → Clear
   - Chrome: `chrome://settings/clearBrowserData` → select **Passwords and sign-in data** → Clear
   - Then try signing in again.

**8. Verify registered MFA methods**:
   - Have the user go to `https://aka.ms/mfasetup` and confirm they have at least one method registered
   - If only SMS is registered and the policy requires Authenticator app, they need to add it
   - **Global Admin note:** Microsoft's security baseline often requires the **Microsoft Authenticator app** specifically for admin portal access — SMS alone may not be sufficient

**9. Check Conditional Access policies** (admin side):
   - `https://entra.microsoft.com` → Identity → Protection → Conditional Access → Policies
   - Look for policies targeting **Global Admin role** or **All Cloud Apps**
   - Check if the policy requires a specific **Authentication Strength** (e.g. "Phishing-resistant MFA", "MFA with passwordless")
   - If Authentication Strength is set, verify the user has enrolled in a method that satisfies it
   - **Note:** Even if CA policies are set to **Report-only**, Microsoft's built-in admin portal baseline still enforces MFA for Global Admins — CA policy state may show the wrong culprit

### Verification

After applying the fix, the user should be able to:
- Sign in without seeing the "Let's try something else" prompt
- Complete the sign-in with their registered MFA method
- Access the admin portal or resource they were trying to reach

---

## Key Considerations for K-12

- **Teachers have phones** — Microsoft Authenticator app works on both iOS and Android. No hardware cost.
- **Number matching is critical** — Without it, push notifications are vulnerable to MFA fatigue attacks.
- **Lost/changed phones** — Have a process for teacher phone swaps. The Authenticator app needs to be re-enrolled.
- **TAPs for new hires** — Temporary Access Passes are great for onboarding new teachers who haven't set up MFA yet.
- **Staff communication is essential** — Teachers will ignore the migration if not told. Use the school's existing communication channels.
- **Fallback methods** — Consider keeping Software OATH (TOTP) as a secondary option. Teachers can use Google Authenticator or Authy.

---

## Microsoft Docs References

- Authentication methods overview: `https://learn.microsoft.com/en-us/entra/identity/authentication/concept-authentication-methods`
- Authentication methods policy migration: `https://learn.microsoft.com/en-us/entra/identity/authentication/how-to-authentication-methods-manage`
- Phishing-resistant MFA deployment: `https://learn.microsoft.com/en-us/entra/identity/authentication/how-to-mfa-phishing-resistant-deployment`
- MFA registration: `https://learn.microsoft.com/en-us/entra/identity/authentication/how-to-mfa-registration`