# NavigationDisallowed.ReactView 403 — Entra Admin Portal Access

## When to Use This Reference

When a user reports a 403 error with `"contentName": "NavigationDisallowed.ReactView"` on entra.microsoft.com — especially when they have an Entra role (e.g. Global Reader) assigned via group membership, or when they can access Intune but not Entra/M365 admin portals.

## Error Signature

```json
{
  "shellProps": {
    "sessionId": "...",
    "extName": "Microsoft_AAD_IAM",
    "contentName": "NavigationDisallowed.ReactView",
    "code": 403
  },
  "error": {
    "message": "Insufficient privileges to complete the operation.",
    "code": 403
  }
}
```

This is a **permissions/authorization failure**, not a network error or UI glitch. The portal's React view framework loaded the Entra ID extension (`Microsoft_AAD_IAM`) but the backend returned 403 — the user's token lacks the required permissions for the requested blade.

## Root Cause Triaging (Priority Order)

### 1. Group is NOT a role-assignable group (MOST LIKELY)

To assign a Microsoft Entra role (e.g. Global Reader) to a group, the group **must** be created with `isAssignableToRole=true` (the "Microsoft Entra roles can be assigned to the group" option set to Yes at creation time). This property is **immutable** — it cannot be added to an existing group.

**Source**: [Use Microsoft Entra groups to manage role assignments](https://learn.microsoft.com/en-us/entra/identity/role-based-access-control/groups-concept)

> "To assign a role to a group, you must create a new security or Microsoft 365 group with the isAssignableToRole property set to true."
> "You can only set the isAssignableToRole property … for new groups. The isAssignableToRole property is immutable. Once a group is created with this property set, it can't be changed."

**Check**: Go to Microsoft Entra admin center > Groups > [group name] > Properties. Look for "Microsoft Entra roles can be assigned to the group" — this must be Yes.

**If the group is not role-assignable**: Create a new role-assignable group, assign Global Reader to it, and add the user as a member.

### 2. PIM-Eligible Role Not Activated

If the role was assigned via Privileged Identity Management (PIM) as **eligible** (not "active"), the user must activate it before accessing the portal. Without activation, the portal returns 403.

**Source**: [Activate Microsoft Entra roles in PIM](https://learn.microsoft.com/en-us/entra/id-governance/privileged-identity-management/pim-how-to-activate-role)

> "Microsoft Entra PIM creates active assignment (assigns user to a role) within seconds. … If application previously cached the fact that user does not have a role – when user tries to access application again, access may not be provided."

**Fix**: Instruct user to activate the role via PIM, or change the assignment from Eligible to Active.

### 3. Conditional Access Policy Blocking

Conditional Access policies targeting the **Windows Azure Service Management API** application affect the Entra admin center and Azure portal. Policies targeting **Microsoft Admin Portals** also affect entra.microsoft.com and admin.microsoft.com.

**Source**: [Targeting Resources in Conditional Access](https://learn.microsoft.com/en-us/entra/identity/conditional-access/concept-conditional-access-cloud-apps)

> "Windows Azure Service Management API: When you target the Windows Azure Service Management API application, policy is enforced for tokens issued to a set of services closely bound to the portal. This grouping includes … Azure portal, which also covers the **Microsoft Entra admin center**."

**Why Intune works but Entra doesn't**: Intune uses its own RBAC and is governed by the Intune service, not the Windows Azure Service Management API. A CA policy blocking the latter would block entra.microsoft.com and admin.microsoft.com but NOT intune.microsoft.com.

**Check**: Review sign-in logs for the user — look for CA policy evaluation details. Check for policies targeting:
- Windows Azure Service Management API (app ID: `797f4846-ba00-4fd7-ba43-dac1f8f63013`)
- Microsoft Admin Portals (includes Azure portal app ID: `c44b4083-3bb0-49c1-b47d-974e53cbdf3c`)
- All resources (formerly "All cloud apps")

### 4. MFA Registration Required But Not Completed

If security defaults (Free tier) or a CA policy requires MFA, and the user hasn't registered, the sign-in is blocked. However, this typically produces a **different error** (not the ReactView 403) — it appears as an MFA registration prompt that fails, or a "your sign-in was blocked" message.

**Source**: [Security defaults](https://learn.microsoft.com/en-us/entra/fundamentals/security-defaults)

> "After this setting is enabled, all users in the organization will need to register for multifactor authentication."

**Note**: As of July 29, 2024, the 14-day grace period for MFA registration was removed for new tenants.

### 5. License Issues

**Group-based role assignment** requires a Microsoft Entra ID P1 license. **PIM** requires a P2 license. **Conditional Access** requires P1. However, **using built-in roles is free**, and basic portal access with a directly-assigned role works with Free tier.

**Source**: [Microsoft Entra licensing](https://learn.microsoft.com/en-us/entra/fundamentals/licensing)
> "Using built-in roles in Microsoft Entra ID is free."

### 6. "Restrict Access to Microsoft Entra Administration Portal" Setting

The tenant-level setting `Restrict access to Microsoft Entra administration portal` adds friction for non-admins but **does not apply to users with an administrative role** (including custom roles). It is explicitly **not a security measure**.

**Source**: [Default user permissions](https://learn.microsoft.com/en-us/entra/fundamentals/users-default-permissions)
> "It does **not** apply to users with an administrative role, including custom roles."
> "Do not rely on this setting as a security control."

### 7. No Built-In "Must Have At Least One Active Directory Role" Gate

The Entra portal does not have a general gate requiring at least one active role. However, the portal blades themselves check permissions — a user with no admin role sees a very limited view (or 403 on specific blades), while a user with an active role sees the full portal for their role.

## Verification Checklist

- [ ] Is the group that the role is assigned to a **role-assignable group** (`isAssignableToRole=true`)? → If not, this is the root cause.
- [ ] Is the role assignment **Active** (not PIM-Eligible)? → If Eligible, the user must activate first.
- [ ] Are there Conditional Access policies targeting **Windows Azure Service Management API** or **Microsoft Admin Portals**? → Check sign-in logs for applied policies.
- [ ] Has the user **registered for MFA**? → Check MFA registration status.
- [ ] Does the tenant have the required **license** (P1 for group-based assignment, P2 for PIM)?
- [ ] Has the user **signed out completely and back in** to get a fresh token with group membership?