# Wazuh email alert routing by alert level

Split Wazuh alert notifications by severity with multiple `<email_alerts>` blocks in
`/var/ossec/etc/ossec.conf`. Each block's `<level>` is a MINIMUM threshold.

```xml
<email_alerts>
  <level>15</level>
  <email_to>critical@example.com</email_to>
</email_alerts>
<email_alerts>
  <level>12</level>
  <email_to>italert@nomma.net</email_to>
</email_alerts>
```

## Pitfalls

- **Level is minimum-only; there is no max-level filter.** A level 15 alert matches BOTH blocks
  and is emailed to both addresses. To land 15 only in the critical inbox, split at the mail layer:
  Gmail filter on the subject (which always contains `Alert level N`), e.g.
  `from:(italert@nomma.net) subject:("Alert level 15")` → Skip Inbox / apply a critical label.
- This is a manager config change with shared blast radius: back up `ossec.conf`, run
  `wazuh-analysisd -t` first anyway, then `sudo systemctl restart wazuh-manager` and confirm
  maild started in `/var/ossec/logs/ossec.log`. Get approval before touching, and route the change
  through the wazuh profile per standing rule.
- `<email_alerts>` can also take `<group>` to route by rule group instead of level, but there is no
  upper-bound level option, so severity tiers above a threshold always need the mail-layer split.
