# Wazuh Office 365 Module: setup and troubleshooting

Setup and diagnosis for the Wazuh modulesd:office365 collector. Most failures produce zero data silently — the module polls cleanly and Microsoft returns an empty box. This reference covers the layer-ordered isolation path, config, error signatures, and tenant-side prerequisites.

## Root cause pyramid (check in order)

1. **Config not present** — no `<office365>` block in `/var/ossec/etc/ossec.conf`. Module never started.
2. **Auth/network error** — ossec.log shows token or curl failures. Bad/expired client secret, blocked outbound 443, wrong tenant_id.
3. **Tenant returning empty** — module polls cleanly, log shows `Fetching logs for tenant` with no errors, but Microsoft has nothing to give. The #1 cause of the silent-zero symptom.
4. **Rules/decoder fault** — archives have raw events but no alerts fire. Custom decoder intercepting the O365 payload, duplicate rule IDs killing the stock ruleset, or custom rules using wrong field prefix.
5. **Dashboard filter** — indexer has alerts under `rule.groups: "office365"` but module panel shows empty. Extra restrictive filter or time window.

## Check 1 — Config present and enabled

```bash
grep -n -A 25 '<office365>' /var/ossec/etc/ossec.conf
```

Must see: `enabled=yes`, `<api_auth>` with `tenant_id`, `client_id`, `client_secret` (or `client_secret_path`), `api_type=commercial`, and at least one `<subscription>` under `<subscriptions>`.

Reference config:
```xml
<office365>
  <enabled>yes</enabled>
  <interval>1m</interval>
  <curl_max_size>1M</curl_max_size>
  <only_future_events>yes</only_future_events>
  <api_auth>
    <tenant_id>YOUR_TENANT_ID</tenant_id>
    <client_id>YOUR_CLIENT_ID</client_id>
    <client_secret>YOUR_CLIENT_SECRET</client_secret>
    <api_type>commercial</api_type>
  </api_auth>
  <subscriptions>
    <subscription>Audit.AzureActiveDirectory</subscription>
    <subscription>Audit.Exchange</subscription>
    <subscription>Audit.SharePoint</subscription>
    <subscription>Audit.General</subscription>
  </subscriptions>
</office365>
```

Missing block → add it and restart. `only_future_events=yes` means only events after restart are collected; set to `no` temporarily to force a backfill for testing, then revert.

## Check 2 — Module started and polling cleanly

```bash
grep -i office365 /var/ossec/logs/ossec.log | tail -60
```

**Healthy signatures:**
```
wazuh-modulesd:office365: INFO: Started module.
wazuh-modulesd:office365: INFO: Fetching logs for tenant '<tenant-id>'
```

**Error signatures and their fixes:**

| ossec.log signature | Meaning | Fix |
|---|---|---|
| `Unknown error while getting access token` | OAuth token request failed | Verify tenant_id/client_id/client_secret; regenerate secret in Azure if expired/revoked |
| `No response received when attempting to obtain access token` | Token endpoint unreachable | Check outbound 443 to `login.microsoftonline.com` and proxy config |
| `curl_easy_perform() failed: ...` (timeout/bad URL) | Network/DNS/proxy | Verify outbound connectivity + proxy |
| `Unknown error while managing subscription` | `/subscriptions/start` call failed | Usually downstream of a token/network failure; fix those first |
| `Sending Office365 internal message: ... Unknown error` | MS returned a body Wazuh could not parse | Usually an error body (audit disabled). Go to Check 4 |
| (none of the above, no "Fetching logs") | Module never started/not enabled | Back to Check 1 |

**Known bug (4.13.x/4.14.0):** greedy `NextPageUri` regex appends `X-AspNet-Version:` to content URL, producing `URL using bad/illegal format`. Fixed in 4.14.1. If that exact string appears, upgrade or clear the module bookmark.

If the log is clean with "Fetching logs" and no errors → module is fine. Proceed to Check 4 (tenant side).

## Check 3 — Indexer split (most decisive)

```bash
curl -sk -u admin:'YOUR_PASSWORD' 'https://localhost:9200/wazuh-alerts-*/_count' \
  -H 'Content-Type: application/json' \
  -d '{"query":{"term":{"rule.groups":"office365"}}}'
```

- **count > 0** → module producing, rules firing. Dashboard filter problem (Check 5).
- **count = 0** → check archives:
  ```bash
  sudo grep -c '"integration":"office365"' /var/ossec/logs/archives/archives.json 2>/dev/null
  ```
  - archives populated, alerts empty → rules/decoder fault (custom decoder intercepting O365, duplicate rule IDs, or wrong field prefix `office_365.*` vs `office365.*`)
  - archives empty/absent → tenant returning empty (Check 4) or poor archive config

`archives.json` only exists if `<logall_json>yes</logall_json>`. Absent = inconclusive.

## Check 4 — Tenant side: the #1 cause of silent zero

Three tenant-side conditions that produce a healthy module with no data:

### 4a. Unified audit logging not enabled

In https://purview.microsoft.com → **Audit**: if a banner says **"Start recording user and admin activity"**, auditing is OFF. Click it.

PowerShell confirm:
```powershell
Get-AdminAuditLogConfig | FL UnifiedAuditLogIngestionEnabled
```
`True` = enabled.

**Gotchas:**
- OFF by default for tenants that started as trials (common for K-12/Edu promo tenants).
- Propagation after enabling is officially "up to 60 minutes"; Microsoft Support says **up to 24 hours**, real-world experience is a few hours. During propagation, Purview itself shows "Sorry, we're having trouble figuring out if activity is being recorded."
- The Management Activity API only exposes the **last 7 days** of content. No backfill for older data.

### 4b. Subscription not started / disabled

Wazuh auto-issues `/subscriptions/start` on each scan. Verify subscription list:
```powershell
Invoke-WebRequest -Method Get -Headers $headerParams \
  -Uri "https://manage.office.com/api/v1.0/$tenantGUID/activity/feed/subscriptions/list"
```
Want: each `Audit.*` contentType with `"status": "enabled"`.

Direct content test — request the last 24h for a workload with known activity:
```powershell
Invoke-WebRequest -Method Get -Headers $headerParams \
  -Uri "https://manage.office.com/api/v1.0/$tenantGUID/activity/feed/subscriptions/content?contentType=Audit.AzureActiveDirectory&startTime=<now-24h>&endTime=<now>"
```
- Returns blobs → data exists, fault is on the Wazuh side (Back to Checks 1–3/5).
- Returns 200 with empty `[]` → audit not enabled or not yet propagated. Fix 4a and wait.

### 4c. Azure app permissions

The app registration must have `ActivityFeed.Read` granted under **API permissions → Office 365 Management APIs → Application permissions**, plus **"Grant admin consent"** completed. Without consent the token request fails (usually visible in ossec.log as a token error), but partially-consented apps can also authenticate and return empty content.

`api_type` must match the tenant plan: `commercial` for standard/edu tenants (endpoint `manage.office.com`). GCC/GCC-High tenants use different endpoints and `commercial` would return empty — confirm the tenant's plan, not assumed.

## Check 5 — Dashboard filter / ruleset (only after Check 3 shows alerts in index)

- Stock 4.x ruleset (`0755-office365_rules.xml`, rules 91500–91725) uses group `office365`. Filter `rule.groups: office365` is correct for stock rules.
- If Check 3 shows alerts indexed but module panel empty, open Discover, drop all filters except `rule.groups: "office365"`, widen to Last 7 days. Data there = saved filter or extra condition on the module panel.
- Custom decoder intercepting O365 events before the stock parent (91500, `<decoded_as>office365</decoded_as>`) changes `decoded_as` — stock rule never fires, raw events live in archives only. Review `/var/ossec/etc/decoders/*.xml` for anything matching O365 payload.
- Stock field prefix is `office365.*` (e.g. `office365.Operation`, `office365.UserId`), NOT `data.office365.*` and NOT `office_365.*`. A stock bug in 4.13.x (`office_365.UserId` vs `office365.UserId`, rules 91724/91725) was fixed in 4.14.0. Custom rules using the wrong prefix never match.
- Duplicate rule IDs in the 91531–91725 range silently kill the O365 rules file. After adding custom rules, run:
  ```bash
  sudo grep -rhoE 'id="[0-9]+"' /var/ossec/etc/rules/*.xml | sort | uniq -d
  ```
  Any output is a live collision. Also check:
  ```bash
  sudo grep -iE 'office365|91500' /var/ossec/logs/ossec.log | grep -i error
  ```
  (no output = clean load).

## Decisions summary

| Evidence | Conclusion |
|---|---|
| No `<office365>` block / `enabled=no` | Never configured |
| ossec.log shows token/curl/subscription errors | Auth or network fault |
| ossec.log clean but archives empty | Tenant returning empty content (Check 4) |
| archives populated, alerts empty | Rules/decoder fault (Check 5) |
| alerts indexed under `office365`, dashboard empty | Dashboard filter fault (Check 5) |

## Generating a test event

To confirm the full pipeline end-to-end: run an auditable action in M365 (e.g. from Exchange Online PowerShell create then remove a distribution group), wait 60–90 min (audit pipeline lag), then check the log for `Fetching logs for tenant` and the indexer count query. If Purview audit was just enabled, there is no test shortcut — the API returns nothing until propagation finishes (up to 24h).

## Sources

- Wazuh office365 module reference: https://documentation.wazuh.com/current/user-manual/reference/ossec-conf/office365-module.html
- Monitoring Office 365 audit logs (app reg, permissions, consent): https://documentation.wazuh.com/current/cloud-security/office365/monitoring-office365-activity.html
- MS Management Activity API: https://learn.microsoft.com/en-us/office/office-365-management-api/get-started-with-office-365-management-apis
- MS troubleshooting (audit must be enabled, 60-min propagation, 7-day window): https://learn.microsoft.com/en-us/office/office-365-management-api/troubleshooting-the-office-365-management-activity-api
- Wazuh issue #34320 — "Tenant does not exist" = audit log not enabled; 24h propagation.
