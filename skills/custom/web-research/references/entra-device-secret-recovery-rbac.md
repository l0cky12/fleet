# Microsoft Entra and Intune device-secret recovery RBAC

Use for Microsoft Learn research on least-privilege human access to **Windows BitLocker recovery keys** and **cloud-backed Windows LAPS passwords** for Intune-managed devices. Keep Entra directory RBAC, Intune RBAC, and on-premises AD authorization distinct.

## Exact Entra custom-role resource actions

Use the narrowest applicable actions:

```text
microsoft.directory/bitlockerKeys/key/read
microsoft.directory/deviceLocalCredentials/password/read
```

- `microsoft.directory/bitlockerKeys/key/read` returns BitLocker metadata and recovery keys. Do not add `microsoft.directory/bitlockerKeys/metadata/read` for a key reader; it is metadata only.
- `microsoft.directory/deviceLocalCredentials/password/read` returns Windows LAPS metadata and the password. Do not add `microsoft.directory/deviceLocalCredentials/standard/read` for a password reader; it excludes passwords and is redundant here.

A combined Entra custom role with only these actions is the least-privilege directory design when the operator must read both secrets. Custom Entra roles require P1/P2.

## Built-in Entra role matrix

| Need | Built-in roles documented with access | Least-privilege caveat |
|---|---|---|
| BitLocker recovery key | Cloud Device Administrator, Helpdesk Administrator, Global Administrator | Helpdesk Administrator lacks Windows LAPS password read; the other two are broader than secret read. |
| Windows LAPS password | Cloud Device Administrator; Intune Service Administrator / Intune Administrator | Both are broader than the exact custom action. |
| Windows LAPS metadata only | Helpdesk Administrator, Security Administrator, Security Reader (also the two roles above) | Does not disclose the password. |

## Administrative Unit (AU) scope

For device-scoped support boundaries, assign the Entra custom role at an AU that contains the actual Entra **device objects**. Its `directoryScopeId` is:

```text
/administrativeUnits/<AU-object-ID>
```

Cloud Device Administrator and qualifying custom roles can be AU-scoped. A custom role qualifies when it contains an action relevant to users, groups, or devices. Confirm both effective AU device membership and the actual assignment scope; Intune scope groups/tags do not replace Entra AU authorization.

Microsoft documents an Autopilot caveat: after device reuse with a new owner, custom-role or AU-scoped administrators can lose BitLocker recovery-key access and require a non-scoped administrator.

## Intune RBAC: portal visibility and remote actions

Intune RBAC is a separate plane. Assign roles to an admin group, scope it with **Scope (Groups)** to target devices, and apply matching **Scope (Tags)** for object visibility. Multiple Intune assignments can accumulate permissions.

### Strict read-only constraint

Do not claim the Intune admin-center UI has a purely read-only secret-view permission:

- Microsoft documents BitLocker management with `Remote tasks: Rotate BitLockerKeys (preview)`; built-in choices include Help Desk Operator and Endpoint Security Manager.
- Microsoft documents that Intune UI use to view **or** rotate Windows LAPS requires this custom Intune role set:

```text
Managed devices: Read
Organization: Read
Remote tasks: Rotate Local Admin Password
```

`Rotate Local Admin Password` is not in an Intune built-in role or in the Entra Intune Administrator role, and it permits rotation. If the requirement is genuinely secret read only, favor the Entra custom-role recovery experience rather than granting this Intune remote-task action.

## Storage model determines the authorization model

- This Entra RBAC model is only for **Windows LAPS backed up to Microsoft Entra ID**. The Intune pane cannot reveal a password backed up to Windows Server Active Directory.
- Windows LAPS supports Entra-joined and hybrid-joined devices, not Entra-registered devices. Hybrid devices back up to either Entra ID or Windows Server AD, not both.
- Windows LAPS backed up to Windows Server AD requires AD OU ACL/read permissions and, when used, decryption authorization. Legacy Microsoft LAPS/emulation is AD-only; Entra `microsoft.directory/...` actions do not authorize either AD scenario.
- Legacy Microsoft LAPS is deprecated on newer Windows versions; Microsoft recommends migration to native Windows LAPS.

## Evidence URLs

- https://learn.microsoft.com/en-us/entra/identity/role-based-access-control/custom-device-permissions
- https://learn.microsoft.com/en-us/entra/identity/devices/howto-manage-local-admin-passwords
- https://learn.microsoft.com/en-us/intune/device-configuration/endpoint-security/encrypt-bitlocker-windows
- https://learn.microsoft.com/en-us/intune/device-security/laps/overview
- https://learn.microsoft.com/en-us/intune/device-security/laps/deploy-policy
- https://learn.microsoft.com/en-us/entra/identity/role-based-access-control/manage-roles-portal
- https://learn.microsoft.com/en-us/intune/fundamentals/role-based-access-control/assign-role
- https://learn.microsoft.com/en-us/intune/fundamentals/role-based-access-control/scope-tags
- https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-overview
- https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-scenarios-legacy
- https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-scenarios-windows-server-active-directory
