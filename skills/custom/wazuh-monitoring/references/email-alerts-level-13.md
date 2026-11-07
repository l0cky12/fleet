# Wazuh Email Alerts for Level >= 13 — NOMMA Implementation Guide

Wazuh manager 4.14.x, Debian, on-prem. Email = Google Workspace.

## Design Decision (verified against Wazuh + Google docs)

Wazuh `ossec-maild` sends plain SMTP and **only to port 25, with no SMTP authentication**. That rules out smtp.gmail.com:587 (SASL). Two viable paths for a Google Workspace domain:

| Path | How | Verdict |
|------|-----|---------|
| **Workspace SMTP relay (recommended)** | Manager → `smtp-relay.gmail.com:25`, authenticated by **source IP allowlist** in Google Admin. No credentials exist anywhere — inherently satisfies the "never hardcode secrets" rule. | ✅ Use this |
| Postfix local relay with SASL → smtp.gmail.com:587 | Wazuh → localhost:25 → Postfix → Google with app-password in `/etc/postfix/sasl_passwd` | Fallback only; stores a secret on disk, more moving parts |

SMTP relay prerequisites (Google Admin → Apps → Google Workspace → Gmail → Routing → **SMTP relay service**):
- Allowed senders: **"Only addresses in my domains"** (e.g. `wazuh-alerts@nomma-domain`) — Wazuh's `email_from` must match the domain.
- Authentication: **"Only accept mail from the specified IP addresses"** → add the Wazuh manager's **public** egress IP (if the manager sits behind NAT, use the NAT IP). Keep the range as tight as possible.
- Security: "Require TLS" can stay ON if you point Postfix-style TLS at Google; Wazuh maild does STARTTLS opportunistically but is not a full TLS client — if delivery fails with TLS required, toggle it off (IP-allowlist auth is still restrictive). Verify on test send.
- If the manager is fully on-LAN with no outbound 25 (ISPs commonly block it), test `telnet smtp-relay.gmail.com 25` from the manager FIRST; if blocked, use the Postfix fallback.

## Phase 1 — Read-only discovery (no changes)

```bash
# Current global/alerts config on manager
sed -n '/<global>/,/<\/global>/p' /var/ossec/etc/ossec.conf
sed -n '/<alerts>/,/<\/alerts>/p' /var/ossec/etc/ossec.conf

# Confirm JSON output stays on (maild REQUIRES alerts.json enabled)
grep -E 'jsonout_output|alerts_log' /var/ossec/etc/ossec.conf

# Baseline: how loud is level >=13 right now? (approx daily volume)
jq -c 'select(.rule.level >= 13)' /var/ossec/logs/alerts/alerts.json \
  | grep -c "$(date +%Y-%m-%d)" || true

# Outbound SMTP reachability (do this before touching any config)
timeout 10 bash -c 'exec 3<>/dev/tcp/smtp-relay.gmail.com/25' && echo "port 25 OK"
```

If `jq` shows more than ~20 level-13+ alerts/day, set `<email_maxperhour>` accordingly (default 12 — you WILL hit it during an incident).

## Phase 2 — Google Admin (no server changes)

1. Admin console → SMTP relay service → Add route (as above). Save.
2. Record the chosen sender address, e.g. `wazuh-alerts@<nomma-domain>` (create the user or use an existing mailbox/alias; "Only addresses in my domains" needs the domain, not necessarily a licensed user).

## Phase 3 — Manager config

Edit `/var/ossec/etc/ossec.conf` via **SSH** (dashboard editor can mangle XML — known pitfall). Back up first: `cp /var/ossec/etc/ossec.conf /var/ossec/etc/ossec.conf.bak.$(date +%F)`.

```xml
<ossec_config>
  <global>
    <!-- ...existing global settings remain; ADD: -->
    <email_notification>yes</email_notification>
    <smtp_server>smtp-relay.gmail.com</smtp_server>
    <email_from>wazuh-alerts@<nomma-domain></email_from>
    <email_to>it-team@<nomma-domain></email_to>
    <email_maxperhour>30</email_maxperhour>
    <email_ids>12</email_ids>
  </global>

  <alerts>
    <log_alert_level>3</log_alert_level>
    <email_alert_level>13</email_alert_level>   <!-- the ask: all alerts level >= 13 -->
  </alerts>
</ossec_config>
```

- `<email_alert_level>13` = email every alert **level 13 and above** (threshold, not exact-match).
- `<email_ids>12</email_ids>` = include alert ID in the email body (useful triage).
- Multiple recipients: repeat `<email_to>` per address.
- Do NOT disable `jsonout_output`/`alerts_log` — maild breaks silently without alerts.json (documented Wazuh behavior).

Validate + restart:
```bash
apt install libxml2-utils -y   # Debian pkg name; binary is still xmllint
xmllint --noout /var/ossec/etc/ossec.conf
systemctl restart wazuh-manager
journalctl -u wazuh-manager --since "1 min ago" | grep -iE "error|invalid"
```

## Phase 4 — Small-pilot verification

1. **Controlled test alert.** Run on any agent or the manager:
   ```bash
   logger "nomma-email-pilot test"   # low level — will NOT email; skip to step 2 for a real trigger
   ```
   Level 13+ is hard to trigger benignly. Two clean options:
   - Temporarily lower the threshold to `10` for the pilot, confirm delivery, then set back to 13.
   - Or create a throwaway test rule in `local_rules.xml` (ID from the **104000–104099** range; 102xxx/103xxx are taken by NOMMA FIM/Docker rules) with `level="13"` firing on a benign log line, then remove it.

   **Rule-applied `alert_by_email` option vs threshold:** a rule with `<options>alert_by_email</options>` may
   or may not trigger email when its level is below `email_alert_level` — Wazuh maild behavior on this
   corner case varies across versions. When alert_by_email alone produces no email, bump the rule level
   to meet the threshold (`level="12"` for email_alert_level=12): a one-level increment from 10→12 or
   11→12 changes dashboard severity insignificantly and eliminates the uncertainty in one sed command.
2. Watch delivery:
   ```bash
   tail -f /var/ossec/logs/ossec.log | grep -i "mail\|sent email"
   ```
   Expected: `Sent email to ...` lines; recipient mailbox receives "Wazuh Notification".
3. **Negative test:** confirm a level-3 event (e.g. `logger` test) does NOT email.
4. Check Google Admin → Gmail log search to see the relay route was used (helps debug when nothing arrives).
5. After 1 week, review volume/noise and recipients; adjust `email_maxperhour` if maild logs throttling (`(7660): Maximum number of emails to be sent per hour reached`).

## Granular option (later, optional)

Per-group routing via `<email_alerts>` blocks (e.g. send only `authentication_failure` group to one address, with `<do_not_delay>yes</do_not_delay>` to bypass group delay). Requires `<email_alert_level>` base config first; see Wazuh email_alerts reference. Keep it out of scope for the pilot.

## Troubleshooting quick map

| Symptom | Cause / fix |
|---------|-------------|
| `ossec.log`: no mail lines at all | `email_notification` not yes, or no alerts crossed threshold — check pilot rule |
| `Error Sending email to smtp-relay.gmail.com` | Port 25 blocked outbound, or Google rejected sender (email_from not in domain), or IP allowlist missing manager egress IP |
| Mail arrives as spam / rejected | Allowed senders set to "Only registered Apps users" — switch to "Only addresses in my domains" |
| `(7660) max emails reached` | Raise `email_maxperhour`; Wazuh groups/delays non-critical alerts by default |
| Nothing arrives, no errors | `smtp_server` value wrong — `local` is NOT localhost (Wazuh treats it as a hostname and fails silently). Set `<smtp_server>localhost</smtp_server>` when relaying through a local Postfix on 127.0.0.1:25. Also verify `jsonout_output` yes; check Google Gmail log search |
