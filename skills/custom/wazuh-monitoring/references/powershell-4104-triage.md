# PowerShell Event 4104 / Rule 91822 False Positive Triage

**Audience:** IT sysadmin, not a security analyst. Assumes you can read a Wazuh alert but don't know PowerShell internals or attacker tradecraft. Every identification check below is verifiable from the alert JSON itself.

## What Rule 91822 Checks

Fires when any PowerShell script uses the `Invoke-Command` cmdlet (Event ID 4104, level 12). Attackers use this to run remote commands — so Wazuh flags it. But `Invoke-Command` is also used legitimately by Microsoft's own tools to call their internal helper functions.

## The Defender for Endpoint Pattern (Benign)

**Definitive identifier — match ALL three:**

| Field | Expected value |
|-------|---------------|
| Script path | `C:\ProgramData\Microsoft\Windows Defender Advanced Threat Protection\DataCollection\*.ps1` |
| ETW provider | `Microsoft.Windows.Sense.CollectionEtw` (shown in C# code inside the script as `new EventSource("Microsoft.Windows.Sense.CollectionEtw", ...)`) |
| Script name | `GetProductsInformationsFromFiles.ps1` (or similar product-metadata collection scripts) |

**What it actually does:** Scans .exe/.jar/.war files on the machine for product name, vendor, version metadata. Reports back to Defender for Endpoint's cloud. Uses `Invoke-Command` only to call its own local helper functions like `${function:GetExecMetadataFromPath}` — NOT to command a remote machine.

**Why it triggers 91822:** The function `PopulateFileEvents` calls `Invoke-Command $function -ArgumentList $filePath.FullName, $sources` where `$function` is a reference to Defender's own helper, not a remote command. Wazuh's rule cannot distinguish this from a malicious remote-execution attempt because it only inspects the presence of the cmdlet, not the argument values.

## Dashboard: Count the Noise

In Wazuh Discover (make sure time range is set wide enough):

```json
rule.id: 91822 AND data.win.eventdata.path: "*Windows Defender Advanced Threat Protection*DataCollection*"
```
→ Count of Defender FP hits. Compare with:

```json
rule.id: 91822 AND NOT data.win.eventdata.path: "*Windows Defender Advanced Threat Protection*DataCollection*"
```
→ Any 91822 hits that are NOT the Defender script — these are the ones to investigate.

If the path filter returns zero results, the field may not be indexed as text. Simpler baseline:

```json
rule.id: 91822
```
Add a **data table** visualization on `agent.name` and `data.win.eventdata.path` to see which agents and paths are involved.

## Testing Suppression Rules with wazuh-logtest

**⚠️ Critical:** Do NOT paste a synthetic one-liner JSON — it goes through the `json` decoder and the eventchannel-specific rules (including 91822) will not fire. Always use the **real raw log line** the manager received.

**Source of the real line:**
- Email alerts include it as "Portion of the log(s)" — that exact `{"win":{"system":...}}` JSON line
- Or pull one from the manager: `grep '"91822"' /var/ossec/logs/alerts/alerts.json | tail -1 | jq -c '.full_log'`

**⚠️ alerts.json extraction trap:** The method below tries to pull the real line from alerts.json, but:
- The log field may be `full_log` OR `log` — try both.
- Do NOT grep by text `DataCollection` alone — that also matches FIM/syscheck registry events about a `DataCollection` registry key (wrong log type). **Filter by rule ID** first.

**⚠️ alerts.json extraction trap:** The method below tries to pull the real line from alerts.json, but:
- The log field may be `full_log` OR `log` — try both.
- Do NOT grep by text `DataCollection` alone — that also matches FIM/syscheck registry events about a `DataCollection` registry key (wrong log type). **Filter by rule ID** first.

**Extraction script (handles both fields, filters by rule ID):**

```bash
sudo python3 -c "
import json
for line in open('/var/ossec/logs/alerts/alerts.json'):
    d = json.loads(line)
    if d.get('rule', {}).get('id') not in (91822, 91823):
        continue
    raw = d.get('full_log') or d.get('log') or ''
    if 'DataCollection' not in raw:
        continue
    open('/root/fp_log.txt', 'w').write(raw)
    open('/root/fp_attack.txt', 'w').write(raw.replace(
        'Windows Defender Advanced Threat Protection\\DataCollection',
        'Users\\student\\AppData'))
    print('extracted, rule', d['rule']['id'])
    break
"
```

Then positive test (expect suppression rule ID) and negative test (expect 91822):

```bash
sudo /var/ossec/bin/wazuh-logtest < /root/fp_log.txt     # expect your rule, level 0
sudo /var/ossec/bin/wazuh-logtest < /root/fp_attack.txt  # expect 91822, level 12
```

**Write files to /root/, NOT /tmp/ — /tmp write failures are known on this environment.**

**Procedure:**

```bash
sudo /var/ossec/bin/wazuh-logtest
```

Paste the full real JSON line and hit Enter. Expected output:

- **Before suppression:** Phase 3 shows `id: '91822'` with `level: '12'`
- **After adding your suppression rule:** Phase 3 shows `id: '<your_suppress_rule>'` with `level: '0'`

Also do a negative test — paste the same JSON but change the path to `C:\\Users\\student\\test.ps1`. It should still fire 91822 at level 12, proving your rule isn't too broad.

**Phase 2 check:** Confirm decoder shows `name: 'windows_eventchannel'`, not `json`. If it shows `json`, you pasted a synthetic event instead of the real one.

## ⚠️ Duplicate Rule IDs: Check Before Adding

The first occurrence of a rule ID wins — the second is **silently ignored** (Wazuh warning 7612). If your rule uses an ID that already exists in any file, the new copy never loads:

```bash
grep -rn 'id="100920"' /var/ossec/etc/rules/
```

If any result is found, increment — `100921`, `100922`, etc. — and re-check each time. This applies to ALL custom rule IDs, not just suppression rules.

## Suppression Rule Template

Add to `/var/ossec/etc/rules/local_rules.xml`:

```xml
<group name="local,suppress_defender_collection">
  <rule id="100920" level="0">
    <if_sid>91822</if_sid>
    <field name="win.eventdata.path">Windows Defender Advanced Threat Protection\\DataCollection</field>
    <description>Defender for Endpoint telemetry collection script (benign, suppressed).</description>
  </rule>
</group>
```

**Field name note:** Inside `<field>` tags, use `win.eventdata.path`, NOT `data.win.eventdata.path`. The `data.` prefix is an Elasticsearch index field, not the decoded rule-matching field.

**Rule ID:** Use 100920 or any free ID in the 100000-100999 range. `systemctl restart wazuh-manager` after adding.

After restart, re-run the dashboard query for `rule.id: 91822` — new alerts from Defender paths should drop to zero within ~30 min (existing alerts remain searchable, just stop alerting).

## Quick Visual: Benign vs. Suspicious

| Signal | Benign (Defender) | Suspicious |
|--------|-------------------|------------|
| Script path | `...\ProgramData\...\Defender Advanced Threat Protection\DataCollection\` | `C:\Users\%username%\AppData\*`, `C:\ProgramData\{random}\*`, network share |
| Process parent | `MsSense.exe` (Defender sensor) | `explorer.exe`, `Outlook.exe`, `winword.exe` |
| ETW provider | `Sense.CollectionEtw` | Absent or unrelated |
| Invoke-Command target | `${function:GetExecMetadataFromPath}` (Defender's own function) | Encoded command, remote IP, `-ComputerName` or `-Session` parameters |
| Repeated | Yes — runs on schedule, multiple agents | Usually one-shot on one machine |