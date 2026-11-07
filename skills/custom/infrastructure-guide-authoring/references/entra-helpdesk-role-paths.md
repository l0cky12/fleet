# Entra Help Desk Role Permission Paths — NOMMA

> **Source:** Tenant-sourced permission list provided by Liam on 2026-07-29. Verified against Microsoft Learn.
> **Context:** Custom Entra roles used by Help Desk at NOMMA for the AU-scoped permission model.

## Important: Entra vs Intune RBAC

- **Entra custom roles** use `microsoft.directory/...` permission path strings (documented below)
- **Intune custom roles** use portal checkboxes and Graph API resource action names like `MANAGED_DEVICES_READ`, `REMOTE_TASKS_REBOOT_NOW` — these are NOT `microsoft.directory/...` paths
- BitLocker recovery-key access is an **Entra** permission (`microsoft.directory/bitlockerKeys/key/read`), not an Intune RBAC action — even though the key is surfaced in the Intune Devices blade

---

## Role 1: `NOMMA - Entra - Cadet Profile Editor`

**Scope:** AU - Cadet Users

| Permission path | Description |
|----------------|-------------|
| `microsoft.directory/users/standard/read` | Read basic properties on users |
| `microsoft.directory/users/basic/update` | Update basic properties on users |

**NOT included** (and must not be added):
- `microsoft.directory/users/contactInfo/update` — contact info is broader than basic
- `microsoft.directory/users/assignLicense` — license management
- `microsoft.directory/users/extensionProperties/update` — extension attributes
- `microsoft.directory/users/manager/update` — manager changes
- `microsoft.directory/users/passwordPolicies/update` — password policy
- `microsoft.directory/users/jobInfo/update` — job info
- `microsoft.directory/users/usageLocation/update` — usage location

**Known limitation:** `basic/update` is not a field-level selector. Test which portal fields it allows before production.

---

## Role 2: `NOMMA - Entra - Help Desk BitLocker Recovery Key Reader`

**Scope:** AU - Help Desk Supported Devices

| Permission path | Description |
|----------------|-------------|
| `microsoft.directory/bitlockerKeys/key/read` | Read BitLocker metadata and recovery key |

**Alternative (metadata only, no key reveal):**
| Permission path | Description |
|----------------|-------------|
| `microsoft.directory/bitlockerKeys/metadata/read` | Read BitLocker key metadata only (no recovery key) |

**NOT included** (device management):
- `microsoft.directory/devices/delete` — delete devices
- `microsoft.directory/devices/disable` — disable devices
- `microsoft.directory/devices/enable` — enable devices

---

## Role 3: Helpdesk Administrator (built-in, AU-scoped fallback)

**Scope:** AU - Cadet Users, AU - Teacher Users, AU - Security Users

This is a **built-in** Entra role, not a custom role. It is assigned at AU scope. Its effective permissions include:
- `microsoft.directory/users/password/update` — reset password
- `microsoft.directory/users/invalidateAllRefreshTokens` — revoke active sessions (the unavoidable side effect)

There is no `microsoft.directory/users/password/update` available for **custom** Entra roles — it's a built-in-role-only action. This is why the design uses either the workflow (no session revoke) or the built-in Helpdesk Administrator role (with session-revoke exception documented).

---

## Other relevant device permissions (available but NOT granted)

From the tenant's available permission list:

| Permission path | Use case | Grant? |
|----------------|----------|:------:|
| `microsoft.directory/devices/standard/read` | Read basic device properties | ❌ Not needed for BitLocker-only scope |
| `microsoft.directory/devices/registeredOwners/read` | Read device owners | ❌ Not in scope |
| `microsoft.directory/devices/registeredOwners/update` | Change device ownership | ❌ Not granted |
| `microsoft.directory/devices/registeredUsers/read` | Read registered users | ❌ Not granted |
| `microsoft.directory/devices/registeredUsers/update` | Update registered users | ❌ Not granted |
| `microsoft.directory/devices/delete` | Delete devices | ❌ Denied |
| `microsoft.directory/devices/disable` | Disable devices | ❌ Denied |
| `microsoft.directory/devices/enable` | Enable devices | ❌ Denied |

---

## Intune custom role: original (7-permission) definition

Role: `NOMMA - Intune - Help Desk Device Support`

Uses Graph API resource action names, not permission path strings:

**Allowed (7):**
- `ORG_READ`
- `MANAGED_DEVICES_READ`
- `MANAGED_DEVICES_UPDATE`
- `MANAGED_DEVICES_SET_PRIMARY_USER`
- `REMOTE_TASKS_REBOOT_NOW`
- `REMOTE_TASKS_SYNC_DEVICE`
- `REMOTE_TASKS_WINDOWS_DEFENDER_SCAN`

**Not allowed (everything else — ~50+ individual permissions including wipe, retire, delete, policy, app, enrollment, RBAC, security baseline actions).**

---

## Intune custom role: expanded definition (per Liam's request, 2026-07-29)

Same role name, significantly broadened scope. Adds the following to the original 7:

### Newly allowed permissions (add to existing 7):

| Category | Graph Resource Action | What it enables |
|----------|---------------------|-----------------|
| Remote tasks | `REMOTE_TASKS_WIPE` | Factory reset a device |
| Remote tasks | `REMOTE_TASKS_CLEAN_PC` | Autopilot Reset / Fresh Start |
| Remote tasks | `REMOTE_TASKS_ROTATE_LOCAL_ADMIN_PASSWORD` | Rotate LAPS password |
| Managed devices | `MANAGED_DEVICES_VIEW_REPORTS` | View device reports |
| Device compliance | `DEVICE_COMPLIANCE_POLICIES_READ` | View compliance status/policies |
| Mobile apps | `MOBILE_APPS_READ` | View all apps assigned to devices |
| Managed apps | `MANAGED_APPS_READ` | View managed app configurations |
| Enrollment programs | `ENROLLMENT_PROGRAMS_READ` | View enrollment program tokens/profiles |
| Autopilot | `AUTOPILOT_PROFILES_READ` | View Autopilot deployment profiles |

### Additional Entra permission needed (NOT part of Intune role)

To move devices in and out of the device scope group (`NOMMA - Devices - Help Desk Support Scope` or similar), the user needs an **Entra** permission:

```
microsoft.directory/groups.security.assignedMembership/members/update
```

This is scoped to the specific group, not to an AU. It's a separate Entra custom role or an addition to the existing Entra device role.

### Additional Entra device permissions (for new Devices AU scope)

If adding LAPS read capability alongside BitLocker on the Devices AU:

```
microsoft.directory/deviceLocalCredentials/password/read
```

Optionally also:
```
microsoft.directory/devices/standard/read
microsoft.directory/devices/registeredOwners/read
microsoft.directory/devices/registeredUsers/read
```

### Caveats from Liam's design decisions

| Decision | Detail |
|----------|--------|
| Help Desk group name | `NOMMA Help Desk` (not `NOMMA - Role - Help Desk` as the design doc states — verify actual names) |
| License | No test tenant — production only |
| Password reset model | Operational fallback (Helpdesk Administrator at AU scope, session-revoke exception accepted) |
| Role assignment | Permanent group membership, no PIM |

---

## Session-specific troubleshooting: Assign role to AU

When the user cannot find the Help Desk group in the Add assignments flyout:

1. **Click the Groups tab.** The flyout defaults to Users. A group won't appear under Users.
2. **Search the actual group name.** `NOMMA Help Desk` (not `NOMMA - Role - Help Desk`).
3. **Group must be role-assignable.** If the group wasn't created with `isAssignableToRole = true`, it won't appear. The flyout banner says "Only groups eligible for role assignment are displayed."
4. **Propagation delay.** Entra: 15-30 min. Intune: up to 1 hour.