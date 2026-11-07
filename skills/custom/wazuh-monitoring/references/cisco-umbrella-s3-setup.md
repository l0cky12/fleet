# Cisco Umbrella S3 Log Integration — Reference

## How the Integration Works

Cisco Umbrella exports DNS and proxy logs to an Amazon S3 bucket. Wazuh's `aws-s3` wodle with `type="cisco_umbrella"` pulls those logs, decompresses them (gzip CSV), parses them through its built-in decoder, and generates alerts.

No custom scripts, python modules, or external tools are needed — the integration is native in Wazuh 4.x+.

## Prerequisite: Enable S3 Log Export in Umbrella

1. Log into **[dashboard.umbrella.com](https://dashboard.umbrella.com)**
2. Navigate to **Admin** → **Log Management**
3. Under **Log Export**, choose one of:
   - **Cisco-Managed S3 Bucket** (easier — Cisco provisions and rotates, you get IAM credentials)
   - **Self-Managed S3 Bucket** (you own the bucket and IAM policy)

4. For **Cisco-managed**: the dashboard generates IAM-style access key + secret. **Copy both immediately** — they are shown only once. If you lose them, rotate the keys from the same page.

5. Under **Select Logs to Export**, enable:
   - ☑ **DNS Logs** — always enable
   - ☑ **Proxy Logs** — enable if Umbrella proxy is in use
   - ☐ **IP Logs, Firewall Logs, Admin Audit** — available but not consumed by the built-in wodle

6. **Save** configuration. Logs begin writing to S3 within ~10 minutes.

## AWS Credential Setup on Wazuh Server

```bash
# Create the AWS credentials directory if it doesn't exist
mkdir -p /root/.aws

# Write the profile (use a named profile, not "default", to avoid conflicts)
cat > /root/.aws/credentials << 'EOF'
[umbrella]
aws_access_key_id = <YOUR_S3_ACCESS_KEY>
aws_secret_access_key = <YOUR_S3_SECRET_KEY>
EOF

# Secure permissions
chmod 600 /root/.aws/credentials
```

For **Cisco-managed** buckets: the "access key" and "secret key" from the Umbrella dashboard map directly to `aws_access_key_id` and `aws_secret_access_key`.

For **self-managed** buckets: create an IAM user with `s3:GetObject` and `s3:ListBucket` permissions on the Umbrella bucket, then use those IAM keys.

## Wazuh Configuration

Add to `/var/ossec/etc/ossec.conf`:

```xml
<wodle name="aws-s3">
  <disabled>no</disabled>
  <interval>10m</interval>
  <run_on_start>yes</run_on_start>
  <skip_on_error>yes</skip_on_error>

  <bucket type="cisco_umbrella">
    <name><YOUR_S3_BUCKET_NAME></name>
    <path>dnslogs</path>
    <aws_profile>umbrella</aws_profile>
  </bucket>

  <bucket type="cisco_umbrella">
    <name><YOUR_S3_BUCKET_NAME></name>
    <path>proxylogs</path>
    <aws_profile>umbrella</aws_profile>
  </bucket>
</wodle>
```

| Parameter | Value | Note |
|-----------|-------|------|
| `type` | `cisco_umbrella` | **Must be exactly this** — tells Wazuh to use the Umbrella-specific parser |
| `name` | Your S3 bucket name | From Umbrella Log Management page (Cisco-managed) or your own bucket name |
| `path` | `dnslogs` or `proxylogs` | Subfolder within the bucket. Add one `<bucket>` block per path |
| `aws_profile` | `umbrella` | Must match the profile name in `/root/.aws/credentials` |

## Validate the Integration

```bash
# Check config syntax
xmllint --noout /var/ossec/etc/ossec.conf

# Restart manager
systemctl restart wazuh-manager

# Watch for errors
journalctl -u wazuh-manager --since "1 min ago" | grep -i umbrella

# Check in ossec.log for successful runs
grep "aws-s3\|cisco_umbrella" /var/ossec/logs/ossec.log | tail -20

# Expected output shows "Processing finished" or "No new logs" after each cycle
```

## Dashboard Location

- **No dedicated dashboard panel** — logs appear in the **Discover** tab
- Query: `data.integration: cisco_umbrella`
- Or browse the `wazuh-alerts-*` index

## Custom Rules (Recommended)

The built-in Wazuh rules for Cisco Umbrella are minimal. Add rules to `/var/ossec/etc/rules/local_rules.xml`:

```xml
<group name="cisco_umbrella">

  <!-- Base rule to match Cisco Umbrella events -->
  <rule id="101100" level="3">
    <decoded_as>json</decoded_as>
    <field name="data.integration">cisco_umbrella</field>
    <description>Cisco Umbrella: DNS/Proxy event received</description>
    <options>no_full_log</options>
  </rule>

  <!-- Malware block from Umbrella -->
  <rule id="101101" level="10">
    <if_sid>101100</if_sid>
    <field name="data.umbrella.action" type="pcre2">(?i)blocked</field>
    <field name="data.umbrella.categories" type="pcre2">(?i)malware|malicious|phishing|command.and.control</field>
    <description>Cisco Umbrella: Malware domain blocked — $(data.umbrella.domain)</description>
    <group>malware_block,</group>
  </rule>

  <!-- General block (non-malware, e.g. content filtering) -->
  <rule id="101102" level="5">
    <if_sid>101100</if_sid>
    <field name="data.umbrella.action" type="pcre2">(?i)blocked</field>
    <description>Cisco Umbrella: Domain blocked (content policy) — $(data.umbrella.domain)</description>
    <group>content_block,</group>
  </rule>

  <!-- IT device alert for malware block (elevated severity for IT staff) -->
  <rule id="101103" level="12">
    <if_sid>101101</if_sid>
    <field name="data.umbrella.identity_type" type="pcre2">(?i)roaming.client</field>
    <description>Cisco Umbrella: CRITICAL — IT device hit malware block on $(data.umbrella.domain)</description>
    <group>it_security_alert,</group>
  </rule>

</group>
```

**Rule ID allocation:** Use `101100-101199` for Cisco Umbrella rules (safe range above other integrations).

## Known Issues

| Issue | Symptom | Fix |
|-------|---------|-----|
| Logs in `archives.log` but no alerts | Rule `level` too low (default < 3) or custom rules not matching | Check rule IDs, raise levels, use `wazuh-logtest` to debug |
| "No such file or directory" for S3 path | Bucket name wrong or path prefix incorrect | Verify bucket name in Umbrella Dashboard Log Management page |
| 403 on S3 access | IAM keys rotated or expired | Rotate keys in Umbrella Dashboard → Admin → Log Management |
| Empty results in Dashboard | S3 logs need ~10 min to land; integration interval adds another 10 min | Wait 20+ min after enabling, check `ossec.log` for "Processing" |

## Log Field Reference

Key fields in Cisco Umbrella DNS logs (as decoded by Wazuh):

| Field | Description | Example |
|-------|-------------|---------|
| `data.umbrella.timestamp` | Event time | `2026-07-30 14:23:01` |
| `data.umbrella.domain` | Queried domain | `evil.example.com` |
| `data.umbrella.action` | What Umbrella did | `allowed` or `blocked` |
| `data.umbrella.categories` | Threat/content category | `Malware` |
| `data.umbrella.identity` | Who made the query | `it-tech-pc.nomma.lan` |
| `data.umbrella.identity_type` | Roaming Client, Network, AD Connector | `Roaming Clients` |
| `data.umbrella.internal_ip` | Client's internal IP | `10.6.4.50` |
| `data.umbrella.external_ip` | Umbrella resolver IP | | 
| `data.umbrella.dns_type` | Query type | `A` |
| `data.umbrella.dns_response_code` | DNS response code | `NOERROR` |
| `data.umbrella.policy_identity` | Policy that matched | `it-dept` (tag based) |