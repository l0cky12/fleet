# User-Gated Windows Detection Rules (Wazuh 4.x)

Pattern for alerting on user-specific high-consequence Windows events (installs, downloads, file creation) where the alert must:
1. Only fire when the user's UPN/SAM starts with a specific prefix (e.g., `cadet`)
2. Exclude system/background installs (Intune, Action1, SCCM, Windows Update)
3. Not fire on MsiInstaller 1033 events alone (no user field)

## Core design

MsiInstaller events (1033/1034/1035) carry **no user field** — the binary blob is a product GUID and an opaque SID. User-gated alerting on these events is impossible.

**Solution:** source from Security 4688 (process creation with SubjectUserName) or Sysmon EID 1 (User field). These carry the user identity directly.

Intune/Action1/SCCM installs run as `SYSTEM` or the computer account. They are excluded naturally by a `^cadet` user regex on 4688, and explicitly by a level-0 exclusion as belt-and-suspenders.

## Rule template (XML for `local_rules.xml`)

```xml
<group name="cadet_install,">

  <!-- Parent: any new process by a cadet* user.
       Intune/Action1/SYSTEM installs are excluded by design:
       their subject user is computer$ / SYSTEM, never cadet*. -->
  <rule id="101220" level="5">
    <decoded_as>windows_eventchannel</decoded_as>
    <field name="win.system.eventID">^4688$</field>
    <field name="win.eventdata.subjectUserName">(?i)^cadet</field>
    <description>CADET-ACTIVITY: process started by cadet user: $(win.eventdata.subjectUserName)</description>
    <options>no_full_log</options>
    <group>cadet_user,</group>
  </rule>

  <!-- Alert: cadet user launched an installer -->
  <rule id="101221" level="12">
    <if_sid>101220</if_sid>
    <field name="win.eventdata.processName">(?i)(msiexec|setup|installer)\.exe$|\.msi$</field>
    <description>CADET-INSTALL: cadet user ran installer: $(win.eventdata.processName)</description>
    <options>no_full_log</options>
  </rule>

  <!-- Safety net: never alert on SYSTEM/computer-account installs
       even if the user regex is ever relaxed -->
  <rule id="101222" level="0">
    <if_sid>101210</if_sid>
    <field name="win.eventdata.subjectUserName">^SYSTEM$|^\$$</field>
    <description>IGNORE: MSI install by SYSTEM/computer account (Intune/Action1/RMM).</description>
    <options>no_full_log</options>
  </rule>

</group>
```

## Applying the pattern to other scenarios

| Detect | Parent rule fields | Child rule match |
|--------|-------------------|-----------------|
| File download (Sysmon 11) | `win.system.eventID=^11$`, `win.eventdata.user=(?i)^cadet` | `win.eventdata.targetFilename` |
| Browser download (Security 4688) | `win.system.eventID=^4688$`, `win.eventdata.subjectUserName=(?i)^cadet`| `win.eventdata.processName` contains browser |
| Non-installer executable launch | `win.system.eventID=^4688$`, `win.eventdata.subjectUserName=(?i)^cadet`| `win.eventdata.processName` regex `.exe$`, NOT `msiexec|setup` |

## Field reference

| Log source | User field | Note |
|------------|-----------|------|
| Security 4688 | `win.eventdata.subjectUserName` | SAM account name (not UPN). If cadet SAM = cadet UPN prefix, regex `^cadet` works directly. |
| Sysmon EID 1 | `win.eventdata.user` | Username is present (short name or UPN depending on Sysmon version). |
| Sysmon EID 11 | `win.eventdata.user` | File creation — user who created the file. |
| MsiInstaller 1033+ | (none) | No user field available — do not attempt user-gating here. |

## Testing

Archives rotate into dated subdirs. To retrieve a real 4688 event for `wazuh-logtest`:

```bash
zgrep -m1 '4688' /var/ossec/logs/archives/2026/Sep/24/ossec-archive-24.log.gz
```

Paste the full raw line into `wazuh-logtest`. Confirm the decoder shows `windows_eventchannel` (not `json`), and verify the rule fires at the expected level.

For a live endpoint test:

```powershell
# As the target user (e.g., cadetsmith), run:
msiexec /i test.msi /qn
```

Check on the manager:

```bash
tail -f /var/ossec/logs/alerts/alerts.json | grep -E '101220|101221'
```

## Prerequisites

- Windows endpoints must have Security **4688 auditing** enabled (default in Windows 10/11 with advanced audit policy)
- Command line in 4688 requires additional GPO/Intune: `Administrative Templates > System > Audit Process Creation > Include command line in process creation events` — optional but useful
- Sysmon EID 1/11 requires Sysmon installed — use only if already deployed (not worth deploying just for this rule)
- The SubjectUserName field uses SAM account name (`cadetsmith`), not UPN (`cadetsmith@nomma.net`). If cadet SAM names do not start with `cadet`, adjust the regex to match the actual naming convention.
