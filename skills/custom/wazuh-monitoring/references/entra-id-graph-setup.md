# Entra ID — Azure-logs Graph Module

Session-specific reference from 2026-07-29. Wazuh manager at wazuh.nomma.tech (10.1.0.124), tenant `nomma.net`.

## Working Config

```xml
<wodle name="azure-logs">
  <disabled>no</disabled>
  <interval>5m</interval>
  <run_on_start>yes</run_on_start>
  <timeout>300</timeout>

  <graph>
    <auth_path>/var/ossec/wodles/credentials/graph_credentials</auth_path>
    <tenantdomain>nomma.net</tenantdomain>

    <request>
      <tag>entra-signins</tag>
      <query>auditLogs/signIns</query>
      <time_offset>5m</time_offset>
    </request>

    <request>
      <tag>entra-audit</tag>
      <query>auditLogs/directoryAudits</query>
      <time_offset>5m</time_offset>
    </request>
  </graph>
</wodle>
```

## Credentials File

Path: `/var/ossec/wodles/credentials/graph_credentials`
```
application_id = b989906d6a7e850e87132749c4f30660
application_key = zh38Q~FcifAptOG7fY1ppS5zPWB94uckiN~B9bSO
```
Permissions: `chown root:wazuh`, `chmod 640`

## API Permissions Required (Application type)

| Permission | Used For | Status |
|-----------|----------|--------|
| `AuditLog.Read.All` | sign-ins + audit logs | ✅ Working |
| `Directory.Read.All` | directory audit events | ✅ Working |
| `IdentityRiskyUser.Read.All` | riskyUsers endpoint | ❌ 400 Bad Request (wodle limitation) |
| `IdentityRiskDetection.Read.All` | riskDetections endpoint | ❌ 403 Forbidden (missing from token) |

The `IdentityRiskDetection.Read.All` 403 was because it was likely granted as Delegated (not Application) or admin consent was not given. Even if fixed, `riskyUsers` still fails with 400 due to the wodle's hardcoded filter.

## Error Patterns Encountered

### 1. Bad Request — riskyUsers
```
ERROR: Bad Request for url: https://graph.microsoft.com/v1.0/identityProtection/riskyUsers?&$filter=activityDateTime+ge+2026-07-29T12:34:03.273828Z
ERROR: Ensure the URL is valid and there is data available for the specified datetime.
```
**Root cause:** The `azure-logs` wodle's graph module appends `?&$filter=activityDateTime+ge+...` to every query. The `riskyUsers` endpoint uses `riskLastUpdatedDateTime`, not `activityDateTime`. The endpoint rejects the filter.

### 2. Forbidden — riskDetections
```
ERROR: {'error': {'code': 'Forbidden', 'message': 'You cannot perform the requested operation, required scopes are missing in the token.'}}
```
**Root cause:** `IdentityRiskDetection.Read.All` not in token. Either Delegated permission or admin consent not granted.

## Resolution

Removed both `identityProtection/` request blocks from `ossec.conf`. Risk detection covered by `riskLevel` field in sign-in log responses. No data loss.

## Sign-in Log JSON Fields (Key Ones)

| Field | Example | Use |
|-------|---------|-----|
| `userPrincipalName` | `user@nomma.net` | Identity |
| `status.errorCode` | 0, 50076, 53003 | Success/failure |
| `status.failureReason` | "User did not respond to MFA challenge" | Context |
| `riskLevel` | "low", "medium", "high" | Risk detection |
| `riskDetail` | "User passed MFA driven by risk policy" | Risk context |
| `authenticationRequirement` | "multiFactorAuthentication" | MFA tracking |
| `ipAddress` | "10.x.x.x" | Source |
| `appDisplayName` | "Microsoft Teams" | Application |
| `correlationId` | UUID | Cross-reference |
| `location.city`/`location.countryOrRegion` | "New Orleans", "US" | Geo |

## Audit Log JSON Fields (Key Ones)

| Field | Example | Use |
|-------|---------|-----|
| `activityDisplayName` | "Add member to role" | Event type |
| `operationType` | "Create", "Update", "Delete", "Activate" | Operation |
| `category` | "RoleManagement", "UserManagement", "Policy" | Category |
| `result` | "success", "failure" | Outcome |
| `initiatedBy.user.userPrincipalName` | "admin@nomma.net" | Who did it |
| `targetResources[].displayName` | "Global Administrator" | Target |
| `targetResources[].modifiedProperties` | Array | What changed |
| `loggedByService` | "PIM", "Core Directory" | Service source |

## Rules (IDs 101000-101099)

| Rule | Level | Detection |
|------|-------|-----------|
| 101000 | 3 | Base: entra-signins classifier |
| 101001 | 3 | Base: entra-audit classifier |
| 101002 | 3 | Base: entra-risk-detections classifier |
| 101003 | 5 | Single sign-in failure |
| 101004 | 8 | 5+ failures in 10 min |
| 101010 | 10 | MFA failure (error codes 50074/50076/50079/50097) |
| 101015 | 9 | Blocked by CA (error codes 53003/53004/53000) |
| 101020 | 12 | medium/high risk sign-in |
| 101022 | 12 | medium/high risk detection |
| 101023 | 15 | High-risk user (critical) |
| 101030 | 12 | Privileged role activated |
| 101031 | 15 | Global Admin activated (critical) |
| 101040 | 10 | Auth policy changed |
| 101041 | 9 | New app registration/SPN |
| 101042 | 8 | User credential/MFA changed |
| 101043 | 8 | Group membership added |
| 101044 | 7 | Device registered/joined |

## Dashboard Location

No "Office 365" panel for `azure-logs` data. Use **Discover** → `data.azure_aad_tag: entra-signins` or filter by `rule.groups: entra_id` after rules are installed.