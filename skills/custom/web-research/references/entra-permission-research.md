# Entra ID Custom Role Permission Research

## When to Use This Reference

When you need to verify exact `microsoft.directory/...` permission paths for a Microsoft Entra custom role — especially for user management, group management, or AU-scoped delegation.

## The Three-Page Cross-Reference

MS Learn does **not** list all user permissions on one page. You need all three:

| Page | URL Slug | What It Lists |
|---|---|---|
| **User management permissions** | `custom-user-permissions` | Non-privileged user permissions: `standard/read`, `basic/update`, `assignLicense`, `identities/read`, `manager/read`, etc. |
| **Privileged roles & permissions** | `privileged-roles-permissions` | Privileged user permissions: `password/update`, `disable`, `enable`, `invalidateAllRefreshTokens`, `delete`, `restore`, `authenticationMethods/*`, `userPrincipalName/update` |
| **Built-in roles reference** | `permissions-reference` | All permission namespaces across ALL resource types — including `users/create`, `groups/members/update`, `groups/create`, `groups/members/read`, etc. |

### Quick fetch pattern for each page

```bash
# Fetch and extract all microsoft.directory/users/* lines
curl -sL "https://learn.microsoft.com/en-us/entra/identity/role-based-access-control/<slug>" \
  -H "User-Agent: Mozilla/5.0" | python3 -c "
import sys, re, html
c = sys.stdin.read()
c = re.sub(r'<script[^>]*>.*?</script>', '', c, flags=re.DOTALL)
c = re.sub(r'<style[^>]*>.*?</style>', '', c, flags=re.DOTALL)
t = re.sub(r'<[^>]+>', '\n', c)
t = html.unescape(t)
for line in t.split('\n'):
    s = line.strip()
    if 'microsoft.directory/users/' in s or 'microsoft.directory/groups/' in s:
        print(s)
" | sort -u
```

## Common Shorthand Corrections

Users often use shorthand names that differ from the exact MS Learn path. Map them:

| Common Shorthand | MS Learn Exact Path | Notes |
|---|---|---|
| `microsoft.directory/members/update` | `microsoft.directory/groups/members/update` | Falls under `groups` namespace |
| `microsoft.directory/users/license/update` | `microsoft.directory/users/assignLicense` | Exact path is `assignLicense`, not `license/update` |
| `microsoft.directory/users/create` | `microsoft.directory/users/create` | Correct — listed on permissions-reference page |
| `microsoft.directory/users/password/update` | `microsoft.directory/users/password/update` | Privileged — listed on privileged-roles-permissions page |

## Privileged vs Non-Privileged

- **Privileged** permissions require a higher approval gate. The custom role definition will show `"isEnabled": true` for these.
- Non-privileged permissions appear in the GUI permission picker for custom roles.
- Privileged user permissions do **not** appear in the GUI — you must use Graph Explorer or PowerShell to add them to a custom role.

## Permission Descriptions (Key Ones)

| Permission | Description |
|---|---|
| `microsoft.directory/users/standard/read` | Read basic properties on users |
| `microsoft.directory/users/basic/update` | Update basic properties on users |
| `microsoft.directory/users/password/update` | Reset passwords (privileged) |
| `microsoft.directory/users/disable` | Disable users (privileged) |
| `microsoft.directory/users/enable` | Enable users (privileged) |
| `microsoft.directory/users/create` | Create users |
| `microsoft.directory/users/invalidateAllRefreshTokens` | Revoke all refresh tokens (privileged) |
| `microsoft.directory/users/assignLicense` | Manage user licenses |
| `microsoft.directory/users/authenticationMethods/basic/update` | Update authentication methods (privileged) |
| `microsoft.directory/groups/members/update` | Update members of Security/M365 groups (excl. role-assignable) |
| `microsoft.directory/users/delete` | Delete users (privileged) |
| `microsoft.directory/users/restore` | Restore deleted users (privileged) |
| `microsoft.directory/users/userPrincipalName/update` | Update UPN (privileged) |

## AU Scoping Note

Permissions assigned via custom roles can be scoped to an Administrative Unit. When using **Restricted management** AUs:
- Only AU-scoped administrators can modify members/objects inside the AU
- Even Global Administrators cannot modify objects in restricted AUs without explicit AU-scoped assignment
- License assignments and usage location changes CAN still be done for users in restricted AUs

## Graph API Validation

To verify a role definition has the correct permissions before applying:

```http
GET https://graph.microsoft.com/v1.0/roleManagement/directory/roleDefinitions?$filter=displayName eq '<Role-Name>'
```

The response contains a `rolePermissions[].allowedResourceActions` array with all paths.