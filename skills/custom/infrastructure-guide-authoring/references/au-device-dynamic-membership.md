# AU Device Dynamic Membership Rules

> Source: [Microsoft Learn — Manage users or devices for an administrative unit with dynamic membership groups](https://learn.microsoft.com/en-us/entra/identity/role-based-access-control/admin-units-members-dynamic)
> Verified: 2026-07-29

## Key Facts

- AUs can use **Dynamic Device** membership type — set on the AU's **Properties** tab
- Dynamic AUs can only hold **one object type** (users OR devices, not both)
- **Dynamic rules for groups** in AUs are **not supported**
- Requires **Entra ID P1 license per member** (but devices are **free** — no license needed for device members)

## Supported Device Properties for Dynamic Rules

| Property | Example | Notes |
|----------|---------|-------|
| `device.displayName` | `device.displayName -startsWith "NOMMA-"` | |
| `device.deviceOSType` | `device.deviceOSType -eq "Windows"` | Also iPad, iPhone, AndroidEnterprise |
| `device.deviceOSVersion` | `device.deviceOSVersion -startsWith "10.0.1"` | |
| `device.deviceManufacturer` | `device.deviceManufacturer -eq "Dell"` | |
| `device.deviceModel` | `device.deviceModel -eq "Latitude 5420"` | |
| `device.deviceOwnership` | `device.deviceOwnership -eq "Company"` | |
| `device.managementType` | `device.managementType -eq "MDM"` | |
| `device.enrollmentProfileName` | | Autopilot profiles |
| `device.devicePhysicalIds` | `device.devicePhysicalIds -any _ -eq "[OrderID]:179887111881"` | |
| `device.memberOf` **(preview)** | `device.memberOf -any (group.objectId -in ['value'])` | Pulls devices by group membership — matches what user wanted |

## Steps (Entra Admin Center)

1. Open AU > **Properties**
2. Change **Membership type** from `Assigned` to **`Dynamic Device`**
3. Click **Add dynamic query**
4. Use rule builder to enter the device property rule
5. Save

## Limitations

- `device.memberOf` is in **preview** — may not have full GA support
- AU rules use the same attribute set as [dynamic group rules for devices](https://learn.microsoft.com/en-us/entra/identity/users/groups-dynamic-membership)
- Cannot mix user + device dynamic rules in one AU
- PowerShell/Graph API alternative: set `membershipType: "Dynamic"` and `membershipRule` with `deviceOSType -eq 'Windows'` style rules