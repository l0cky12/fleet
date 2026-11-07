# Microsoft Entra Windows LAPS authorization evidence bank

## Scope
Use this reference when researching current Microsoft Learn authorization requirements for retrieving Windows LAPS passwords stored in Microsoft Entra ID. Prefer the official Entra LAPS page and the Intune LAPS pages; distinguish directory RBAC, Microsoft Graph permissions, and Intune RBAC.

## Exact Entra directory actions

Password retrieval requires:

```text
microsoft.directory/deviceLocalCredentials/password/read
```

Metadata without the password requires:

```text
microsoft.directory/deviceLocalCredentials/standard/read
```

Microsoft describes `password/read` as reading all properties of backed-up local administrator credentials, including the password; `standard/read` excludes the password.

## Built-in Entra roles

Microsoft Learn's current LAPS matrix gives password and metadata access to:

- Cloud Device Administrator
- Intune Administrator (role/API name: Intune Service Administrator)

Metadata-only access is listed for:

- Helpdesk Administrator
- Security Administrator
- Security Reader

Do not infer that Global Administrator is the documented least-privilege answer; verify the actual role actions and assignment scope.

## Custom roles, licensing, and scope

Microsoft documents custom Entra roles containing the exact action above. Custom roles require Entra ID P1/P2 licensing. Entra roles normally apply at tenant/directory scope, but built-in and custom roles can be assigned over an Administrative Unit. For LAPS, Microsoft explicitly documents adding devices to an AU and assigning Cloud Device Administrator scoped to that AU. Verify `directoryScopeId` rather than relying on a portal summary.

Microsoft's LAPS page says Conditional Access targeting for password recovery can target supported built-in roles, but explicitly excludes custom and AU-scoped roles from that particular CA role-targeting scenario. This is a CA targeting limitation, not a statement that custom/AU role assignments cannot authorize LAPS.

## Intune RBAC distinction

Intune RBAC is separate from Entra directory RBAC. Entra `deviceLocalCredentials/*/read` controls reading the stored LAPS password/metadata. Intune RBAC controls policy and device-management operations.

For Intune's Rotate local Administrator password device action, Microsoft lists:

```text
Managed devices: Read
Organization: Read
Remote tasks: Rotate Local Admin Password
```

The `Rotate Local Admin Password` action is not included in an Intune built-in role or merely by the Entra Intune Administrator role; Microsoft says to use a custom Intune role. Do not treat Intune scope groups/scope tags as substitutes for an Entra AU or directory-role assignment.

## Microsoft Graph permissions

For `Get-LapsAADPassword` and Graph access:

- `DeviceLocalCredential.ReadBasic.All`: metadata only.
- `DeviceLocalCredential.Read.All`: all LAPS data, including clear-text password.
- `Device.Read.All`: needed when the cmdlet resolves a device name to an ID.
- `DeviceManagementManagedDevices.Read.All`: may also be needed for Microsoft Managed Desktop devices.

App-only Graph application permissions require administrator consent. Delegated Graph access is bounded by both the token's Graph scopes and the signed-in user's effective directory authorization. The Graph credential resource returns `passwordBase64` as a Base64-encoded value.

## Error interpretation

- `403 Forbidden`: insufficient permission or required license; check exact Entra action, Graph permission/admin consent, role scope/AU membership, and licensing.
- `403 Forbidden` with `error=insufficient_claims`: Conditional Access claim requirement, commonly MFA, was not satisfied.
- `401 Unauthorized`: invalid/expired token, wrong tenant, or authentication issue.
- `404 Not Found`: wrong device/resource/endpoint, unsupported object, or deleted device. Microsoft states deleting the Entra device loses the associated stored LAPS credential.
- Metadata succeeds but password retrieval fails: caller likely has only `standard/read` or `DeviceLocalCredential.ReadBasic.All`, not the password permission.
- Intune UI action missing/denied: investigate Intune RBAC permissions, scope groups, and scope tags separately from Entra directory authorization.

## Canonical URLs

- https://learn.microsoft.com/en-us/entra/identity/devices/howto-manage-local-admin-passwords
- https://learn.microsoft.com/en-us/intune/device-security/laps/overview
- https://learn.microsoft.com/en-us/intune/device-security/laps/deploy-policy
- https://learn.microsoft.com/en-us/entra/identity/role-based-access-control/permissions-reference
- https://learn.microsoft.com/en-us/entra/identity/role-based-access-control/manage-roles-portal
- https://learn.microsoft.com/en-us/entra/identity/role-based-access-control/custom-create
- https://learn.microsoft.com/en-us/powershell/module/laps/get-lapsaadpassword
- https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-scenarios-azure-active-directory
- https://learn.microsoft.com/en-us/graph/api/resources/devicelocalcredential?view=graph-rest-1.0
- https://learn.microsoft.com/en-us/graph/permissions-overview
- https://learn.microsoft.com/en-us/graph/errors
