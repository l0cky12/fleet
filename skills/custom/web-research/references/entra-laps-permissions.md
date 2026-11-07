# Microsoft Entra Windows LAPS permission reference

Use this reference when a user can access an Intune device but receives **Access denied** while opening the Windows LAPS password pane.

## Authorization split

Windows LAPS retrieval through the Intune admin center crosses two RBAC systems:

- **Intune RBAC** exposes the device/LAPS action and controls device-management scope.
- **Microsoft Entra directory RBAC** authorizes access to the stored credential secret.

Do not treat `Remote tasks: Rotate Local Admin Password = Yes` as sufficient for password disclosure.

## Exact Entra actions

Password and all backed-up local-admin credential properties:

```text
microsoft.directory/deviceLocalCredentials/password/read
```

Metadata only, excluding the password:

```text
microsoft.directory/deviceLocalCredentials/standard/read
```

## Built-in role matrix

| Built-in role | `standard/read` | `password/read` |
|---|---:|---:|
| Cloud Device Administrator | Yes | Yes |
| Intune Administrator / API role name `Intune Service Administrator` | Yes | Yes |
| Helpdesk Administrator | Yes | No |
| Security Administrator | Yes | No |
| Security Reader | Yes | No |

For least privilege, use a custom Entra role containing only `microsoft.directory/deviceLocalCredentials/password/read` when licensing and scope requirements are satisfied. Do not jump to Global Administrator.

## Scope checks

Verify separately:

1. The Entra role assignment is active and assigned to the actual user or effective group.
2. If AU-scoped, the target **device object** is an effective member of that AU and the assignment has the expected `directoryScopeId`.
3. An Intune scope group contains the target device. Scope tags affect visibility; they are not a substitute for Intune scope groups or Entra AU scope.
4. The user has a fresh token after role changes: sign out, close the browser, use InPrivate, and sign in again.

## Error interpretation

- Intune action missing/greyed out: check all three Intune permissions and Intune assignment scope.
- Intune device opens but LAPS pane says access denied: check Entra `password/read`, role assignment, AU/device scope, and token freshness.
- Metadata visible but password hidden: caller likely has only `standard/read`.
- Password unavailable rather than denied: investigate policy processing, backup directory, join type, and device check-in instead of adding roles.

## Microsoft Learn sources

- https://learn.microsoft.com/en-us/entra/identity/devices/howto-manage-local-admin-passwords
- https://learn.microsoft.com/en-us/intune/device-security/laps/overview
- https://learn.microsoft.com/en-us/intune/device-security/laps/deploy-policy
- https://learn.microsoft.com/en-us/entra/identity/role-based-access-control/permissions-reference
