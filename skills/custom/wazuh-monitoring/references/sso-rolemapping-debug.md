# SSO Role Mapping Debug (Google / SAML)

Captured from NOMMA Wazuh Google SSO troubleshooting, July 2026.

## Symptom

Dashboard shows `AxiosError: Request failed with status code 500` when clicking **Save role mapping** during SSO setup.

## Root Cause

The dashboard **lies** — it wraps the actual 400 as 500. The Wazuh API returns `400 Bad Request` because the role mapping POST body is missing the required `role_ids` reference.

## Diagnostic Commands

```bash
# 1. Check if wazuh-manager is actually running
systemctl status wazuh-manager

# 2. Check the API log for the real response code
tail -f /var/ossec/logs/api.log | grep "POST /security/rules"

# Actual 400 found in the wild:
# POST /security/rules → body: {"name": "Google SSO RO", "rule": {"FIND": {"backend_roles": "Wazuh_access"}}}
# → 400 (missing role_ids — no role selected in UI dropdown)

# 3. Check the dashboard log for the validation message
journalctl -u wazuh-dashboard --since "1 min ago" --no-pager | grep -i error
```

## Fix (Two-Step)

### Step 1: Create the role first

Dashboard → ☰ → **Indexer management** → **Security** → **Roles** → **Create role**

For read-only:
- Name: `wazuh_readonly` (or similar)
- Cluster permissions: `cluster_composite_ops_ro`
- Index: `*`
- Index permissions: `read`
- Tenant permissions: `global_tenant` → check **Read only**

Click **Create role**.

### Step 2: Create the role mapping

☰ → **Indexer management** → **Security** → **Roles mapping** → **Create role mapping**

- Name: `Google SSO Read Only`
- **Roles: select the read-only role you just created** ← THIS is the step users miss
- Custom rules → Add new rule:
  - User field: `backend_roles`
  - Search operation: `FIND`
  - Value: `Wazuh_access`

Click **Save role mapping**.

## Verification

```bash
# Confirm the rule was created
curl -s -u wazuh-wui -k "https://localhost:55000/security/rules?limit=10" | python3 -m json.tool

# Confirm the role exists
curl -s -u wazuh-wui -k "https://localhost:55000/security/roles?limit=10" | python3 -m json.tool
```

## Warnings

- The dashboard will show the spinner forever if the role doesn't exist
- If the API log shows `400` the problem is always the payload, never the server
- `run_as: true` must be set in `/usr/share/wazuh-dashboard/data/wazuh/config/wazuh.yml` (wazuh.yml, not opensearch_dashboards.yml)