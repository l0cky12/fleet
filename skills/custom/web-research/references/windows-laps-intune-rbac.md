# Windows LAPS Intune RBAC reference

## Required Intune permissions

To use the Intune admin center to view or rotate a Windows LAPS local-admin password, Microsoft documents all three permissions:

```text
Managed devices: Read
Organization: Read
Remote tasks: Rotate Local Admin Password
```

`Rotate Local Admin Password` is a specific Intune action. It is not an `Update` permission. Microsoft states that the action is not included in an Intune built-in role or merely by holding the Entra Intune Administrator role; use a custom Intune role.

## Intune assignment verification

Review:

```text
Intune admin center
→ Tenant administration
→ Roles
→ All roles
→ <custom role>
→ Assignments
```

Confirm the operator/group is assigned and the target device is in **Scope (Groups)**. Scope tags control visibility of Intune objects; they do not replace the device scope group.

## Separate secret authorization

The Intune action permission does not itself authorize disclosure of the stored password. The operator also needs this Entra action:

```text
microsoft.directory/deviceLocalCredentials/password/read
```

`microsoft.directory/deviceLocalCredentials/standard/read` is metadata-only.

## Device-side blockers are a different branch

If the error is **Access denied**, investigate authorization first. If access succeeds but no credential is available, check:

- LAPS policy assignment and successful device check-in/policy processing.
- Backup directory is Microsoft Entra ID, not on-premises Active Directory, for Intune portal retrieval.
- Supported Microsoft Entra joined or hybrid joined device; Microsoft Entra registered/workplace-joined devices are unsupported for this Intune LAPS scenario.
- Device is enabled and still exists in Entra.
- The configured local account exists and is the account managed by policy.
- Conflicting LAPS policies are not preventing application.

## Canonical sources

- https://learn.microsoft.com/en-us/intune/device-security/laps/overview
- https://learn.microsoft.com/en-us/intune/device-security/laps/deploy-policy
- https://learn.microsoft.com/en-us/intune/fundamentals/role-based-access-control/create-custom-role
