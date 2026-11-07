# Restricted Management Administrative Units — The Lock-Out Gotcha

> **Source:** [Microsoft Learn — Restricted management administrative units](https://learn.microsoft.com/en-us/entra/identity/role-based-access-control/admin-units-restricted-management)
> **Session context:** NOMMA Help Desk setup, 2026-07-29. The user enabled Restricted Management on an AU and was then unable to assign roles or modify the AU even as a **Global Administrator**.

## What It Does

When the **Restricted management administrative unit** toggle is set to **Yes**, even Global Administrators cannot:
- Add or remove members of the AU
- Change the Restricted Management setting itself
- Manage the AU through the Entra admin center Properties page

The toggle intentionally locks out **everyone** except users explicitly added to a special administrator list for that AU.

## The Trap

The implementation guide (or a well-meaning admin) may say: *"Consider setting this to Yes for defense-in-depth."* But if you do, **you cannot undo it through the GUI** — the toggle is greyed out for everyone, including GA.

If you haven't set it up yet and are the only admin: **don't turn it on until after all configuration is complete.**

If it's already turned on and you're locked out:

## How to Fix (Graph API)

### Option 1: Graph Explorer (browser-based, no PowerShell install)

1. Go to [Graph Explorer](https://developer.microsoft.com/en-us/graph/graph-explorer)
2. Sign in with Global Administrator
3. Run this query to find the AU's Object ID:
   ```
   GET https://graph.microsoft.com/v1.0/directory/administrativeUnits?$filter=displayName eq 'AU - Your AU Name'
   ```
4. Copy the `id` value from the response
5. Run this PATCH to disable Restricted Management:
   ```
   PATCH https://graph.microsoft.com/v1.0/directory/administrativeUnits/{id}
   ```
   Request body:
   ```json
   {
       "isMemberManagementRestricted": false
   }
   ```
6. Response should be `204 No Content` — success
7. Go back to Entra admin center and refresh the AU — toggle is now editable and set to No

### Option 2: PowerShell

```powershell
Connect-MgGraph -Scopes "AdministrativeUnit.ReadWrite.All"

$au = Get-MgDirectoryAdministrativeUnit -Filter "displayName eq 'AU - Your AU Name'"

Update-MgDirectoryAdministrativeUnit -AdministrativeUnitId $au.Id `
    -BodyParameter @{ "isMemberManagementRestricted" = $false }
```

### Option 3: Have another admin add you

If another admin isn't locked out:
1. They navigate to the AU > **Restricted management administrators**
2. They add your Global Admin account to the authorized list
3. You can then manage the AU

## Best Practice

- **Wait until ALL role assignments and membership are configured** before flipping Restricted Management to Yes
- Or skip it entirely and use auditing/dynamic rules as your control instead — they're less brittle
- If you do use it, keep a break-glass account in the Restricted Management administrators list

## Reference

- [Restricted management administrative units](https://learn.microsoft.com/en-us/entra/identity/role-based-access-control/admin-units-restricted-management)
- [Create or delete administrative units](https://learn.microsoft.com/en-us/entra/identity/role-based-access-control/admin-units-manage)
- Graph API: [administrativeUnit resource type](https://learn.microsoft.com/en-us/graph/api/resources/administrativeunit)