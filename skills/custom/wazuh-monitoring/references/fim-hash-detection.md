# FIM / Syscheck Hash-Based Malware Detection

Full reference for the NOMMA Wazuh FIM deployment. Covers hash-based detection logic, rule table, agent config, deployment, and the XML pitfalls encountered.

## Why Hash-Change Detection (No VirusTotal)

VirusTotal enrichment requires an API key and only flags known malware hashes. Hash-change detection alerts on **any** unauthorized file modification — known or unknown — making it self-sufficient and more comprehensive for a K-12 IT admin without a paid VT license. Use VT only as a triage enrichment step (manual lookup), not as the primary detection mechanism.

## Files Created

| File | Path |
|------|------|
| Manager FIM config snippet | `wazuh/manager-config/ossec-manager-fim.conf` |
| Windows agent FIM snippet | `wazuh/agent-config/ossec-agent-windows-fim.conf` |
| FIM hash rules (13 rules, IDs 102000-102099) | `wazuh/rules/0912-nomma-fim-hash.xml` |
| Vault guide | `My Vault/hermes/Wazuh Hash-Based Malware Detection.md` |

All under `/home/liam/Projects/Deploy-Wazuh-At-NOMMA/`.

## Rule Table (IDs 102000-102099)

| Rule ID | Level | Name | Trigger | MITRE |
|---------|-------|------|---------|-------|
| 102000 | 0 | Parent: syscheck event | Built-in rule 550 | — |
| 102001 | 0 | Parent: syscheck alt | Built-in 553,554,596,597,598,716,717 | — |
| 102005 | 5 | File added | syscheck.event=added | T1070.004 |
| 102010 | 7 | File deleted | syscheck.event=deleted | T1070.004 |
| 102015 | 8 | File modified | syscheck.event=modified | — |
| 102020 | 10 | Hash changed | Modified file | T1195, T1554 |
| 102025 | 15 | System binary replaced | Hash change in /bin,/usr/bin,/sbin,/lib,/System32,/SysWOW64,/drivers | T1195, T1554 |
| 102030 | 12 | Critical config changed | Hash change in /etc/shadow,/sudoers,/sshd_config,/passwd,/crontab,/ld.so.preload | T1070.006 |
| 102035 | 10 | Startup path changed | File change in startup folders or Tasks | T1547.001 |
| 102040 | 12 | Wazuh agent tamper | Hash change in ossec-agent or /var/ossec/ | T1562.001 |
| 102045 | 10 | Executable added | New .exe/.dll/.ps1/.bat/.cmd/.scr/.jar in monitored dir | T1204.002 |
| 102050 | 8 | /opt binary changed | Hash change in /opt | — |
| 102090 | 3 | FIM catch-all | Uncategorized syscheck event | — |

## Syscheck Parent Rules

Wazuh built-in rules that syscheck events trigger under:
- **Rule 550**: Integrity checksum changed (file modified)
- **Rule 553**: File deleted
- **Rule 554**: File added
- **Rule 596, 597, 598**: Registry key/value changes (Windows)
- **Rule 716, 717**: File permission/owner/group changes

All FIM custom rules use `<if_sid>550,553,554,...</if_sid>` to anchor on these built-ins.

## Windows Agent FIM Paths (Tiered)

| Tier | Paths | Mode | Purpose |
|------|-------|------|---------|
| 1 — Critical | Startup folders, Tasks, drivers/etc, ossec-agent | Realtime | Persistence, config tamper |
| 2 — System | System32\drivers, System32, SysWOW64, wbem\Repository | Scheduled | Rootkits, DLL hijack |
| 3 — User-writable | ProgramData, Windows\Temp, PowerShell profiles | Scheduled | Dropper staging |

## Deployment Steps (Condensed)

```bash
# 1. Copy rules to manager
cp 0912-nomma-fim-hash.xml /var/ossec/etc/rules/
chown wazuh:wazuh /var/ossec/etc/rules/0912-nomma-fim-hash.xml
chmod 660 /var/ossec/etc/rules/0912-nomma-fim-hash.xml

# 2. Validate XML
xmllint --noout /var/ossec/etc/ossec.conf
xmllint --noout /var/ossec/etc/rules/0912-nomma-fim-hash.xml

# 3. Restart
systemctl restart wazuh-manager

# 4. Verify rules loaded
grep -i "nomma.fim\|102000\|0912" /var/ossec/logs/ossec.log | tail -5
```

## XML Pitfalls Encountered

### `--` (double hyphen) inside XML comments

The XML spec **forbids** the string `--` anywhere inside a `<!-- -->` comment block — not just at the close. Python `xml.etree.ElementTree` and `xmllint` both reject it with: `not well-formed (invalid token)`.

**Bad** — this will fail XML validation:
```xml
<!--
  Step 5: xmllint --noout /var/ossec/etc/ossec.conf
-->
```

**Fix:** Replace double hyphens with a single hyphen in CLI examples inside comment blocks:
```xml
<!--
  Step 5: xmllint -noout /var/ossec/etc/ossec.conf
-->
```

### Manager not directly SSH-accessible

If the Wazuh manager is on an infrastructure network not reachable from the automation environment, create deployable artifacts (config snippets + rule files + vault guide) rather than SSHing in. Document the exact copy/merge/restart steps so the admin can apply them from a jump host.

## Testing a FIM Alert (Quick Smoke Test)

```bash
# Create a test file, then check alert pipeline
echo "fim-test-$(date +%s)" > /etc/fim-test-file.txt
sleep 30
grep "fim-test" /var/ossec/logs/alerts/alerts.json

# Clean up
rm /etc/fim-test-file.txt
```

## Verification Commands

```bash
# Check rule count
/var/ossec/bin/wazuh-control info | grep -i "total rules"

# Check latest syscheck scan finished
grep "Ending syscheck scan" /var/ossec/logs/ossec.log | tail -1

# Check for syscheck errors
grep -i "syscheck\|fim" /var/ossec/logs/ossec.log | grep -iE "error|fail|invalid"
```