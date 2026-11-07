# Office 365 Wodle Setup

Session-specific reference from 2026-07-29. NOMMA Wazuh manager at wazuh.nomma.tech (10.1.0.124), tenant `nomma.net`.

## Distinction from Other Modules

| Module | What It Pulls | API Endpoint |
|--------|--------------|-------------|
| `azure-logs(graph)` | Entra ID sign-ins + directory audits | Microsoft Graph `auditLogs/` |
| `<ms-graph>` | Security alerts, Incidents, Intune audit | Microsoft Graph `security/`, `deviceManagement/` |
| `<office365>` | Exchange, SharePoint, Teams, DLP activity | Office 365 Management Activity API |

**These can coexist.** The user had `<ms-graph>` (the inline-auth module) and `azure-logs(graph)` (the auth-path module) running simultaneously. Adding `<office365>` creates a third parallel feed — no conflict.

## Full Config Snippet

```xml
<office365>
  <disabled>no</disabled>
  <interval>10m</interval>
  <run_on_start>yes</run_on_start>
  <timeout>300</timeout>

  <auth_path>/var/ossec/wodles/credentials/office365_credentials</auth_path>
  <tenant_id>27c6d6f0-6a39-4e3c-ab7e-920751b8abb7</tenant_id>
  <client_id>7cf26eed-ca3f-4be6-aaf3-847b16824216</client_id>

  <subscription>
    <name>Audit.Exchange</name>
    <content_type>Audit.Exchange</content_type>
  </subscription>
  <subscription>
    <name>Audit.SharePoint</name>
    <content_type>Audit.SharePoint</content_type>
  </subscription>
  <subscription>
    <name>Audit.General</name>
    <content_type>Audit.General</content_type>
  </subscription>
  <subscription>
    <name>DLP.All</name>
    <content_type>DLP.All</content_type>
  </subscription>
</office365>
```

## Available Subscription Content Types

| Content Type | What It Covers |
|-------------|----------------|
| `Audit.Exchange` | Mailbox operations, admin actions |
| `Audit.SharePoint` | File operations, sharing, site admin |
| `Audit.General` | Teams, Yammer, PowerApps, Forms |
| `Audit.AzureActiveDirectory` | Entra ID directory events (also covered by `azure-logs`) |
| `DLP.All` | Data Loss Prevention events across workloads |

## Required API Permissions

Add these to the app registration in Azure Portal:
- `ActivityFeed.Read` (Application) — required for all subscriptions
- `ActivityFeed.ReadDlp` (Application) — only if using `DLP.All`

**Grant admin consent** after adding permissions.

## Credentials File

Path: `/var/ossec/wodles/credentials/office365_credentials`
```
application_id = <client_id>
application_key = <client_secret>
```

Permissions: `chown root:wazuh`, `chmod 640`

The credentials file only stores the secret — `tenant_id` and `client_id` come from the XML block directly.

## Troubleshooting

```bash
# Check module lifecycle
grep "office365" /var/ossec/logs/ossec.log | tail -20

# Look for subscription creation
grep -i "subscribe\|subscription\|started\|finished" /var/ossec/logs/ossec.log | grep -i office

# Test API access directly
curl -s -X POST \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "client_id=$(awk '/application_id/{print $3}' /var/ossec/wodles/credentials/office365_credentials)" \
  -d "scope=https://manage.office.com/.default" \
  -d "client_secret=$(awk '/application_key/{print $3}' /var/ossec/wodles/credentials/office365_credentials)" \
  -d "grant_type=client_credentials" \
  "https://login.microsoftonline.com/<tenant_id>/oauth2/v2.0/token"
```

Note the scope is `https://manage.office.com/.default` (not graph.microsoft.com) — Office 365 Management Activity API uses a different resource endpoint.

## Dashboard

Logs appear in the **Office 365** dashboard tab (unlike `azure-logs` data which only shows in Discover). In Discover:

- `data.office365: *`
- `data.office365.subscription: Audit.Exchange`
- `rule.groups: office365`