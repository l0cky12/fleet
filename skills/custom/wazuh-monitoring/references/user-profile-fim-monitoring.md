# User-Profile FIM Monitoring (Student/Scoped Accounts)

Detect students (cadet-prefix accounts) installing programs into their own user profile directories on Windows — executable files added under `AppData` or `Downloads`.

## Why Not Just FIM Everything?

FIM on `C:\Users\*\AppData` with `realtime=yes` doesn't scale — wildcard paths are silently ignored by realtime/whodata (the WhoDar gotcha), and scanning every user's full AppData recursively creates enormous noise from browser caches, temp files, and legitimate app updates. Scoping by account prefix + executable extension keeps alerts actionable.

## Agent-Side syscheck Config

Two entries needed in the agent's `ossec.conf` (or pushed via agent group policy):

```xml
<syscheck>
  <!-- Realtime: concrete paths only. Enumerate each student profile -->
  <directories check_all="yes" realtime="yes" report_changes="no">C:\Users\cadet001\AppData</directories>
  <directories check_all="yes" realtime="yes" report_changes="no">C:\Users\cadet002\AppData</directories>

  <!-- Scheduled scan with wildcard to catch profiles not explicitly listed -->
  <directories check_all="yes">C:\Users\cadet*\AppData</directories>
</syscheck>
```

**Wildcard + realtime coexistence:** `realtime="yes"` on a wildcard path (`C:\Users\cadet*`) is silently ignored — realtime/whodata only operate on concrete paths. But the *same* wildcard path in a `<directories>` element *without* realtime will be expanded during scheduled scans. So list concrete profiles under realtime + a wildcard-only entry for scheduled catch-up.

**report_changes="no"** on realtime paths avoids diff-capturing appdata content (which can include large or sensitive install data). Hash detection alone is sufficient.

## Custom Rule (local_rules.xml)

```xml
<rule id="102060" level="10">
  <if_sid>554</if_sid>
  <field name="syscheck.path" type="pcre2">(?i)^C:\\Users\\cadet.*\\(AppData|Downloads)\\.*\.(exe|msi|bat|ps1|scr|com)$</field>
  <description>Cadet installed/added an executable in their profile: $(syscheck.path)</description>
  <group>cadet_software,user_profile_install,</group>
</rule>
```

- `if_sid=554` anchors on built-in *file added* events (the parent for new-file detection)
- PCRE2 path pattern: case-insensitive `(?i)`, doubled backslashes for XML
- Matches `C:\Users\cadet<anything>\AppData\...` or `C:\Users\cadet<anything>\Downloads\...` with `.exe`, `.msi`, `.bat`, `.ps1`, `.scr`, or `.com` extension
- Raise level to 12 or 15 if the file also triggers a hash-change or appears in `C:\Users\cadet*\AppData\Roaming\Microsoft\Windows\Start Menu` (persistence indicator)

## Verification

```bash
# Confirm rule fired
grep "102060" /var/ossec/logs/alerts/alerts.json | tail -5

# Test via wazuh-logtest with a fabricated FIM event:
# { "syscheck": { "path": "C:\Users\cadet003\AppData\Local\Temp\bad.exe", "event": "added" } }
```

## Entra Email Correlation (Optional)

If the local username doesn't match the email prefix (e.g. username `jdoe` -> email `cadet.jdoe@school.edu`), join via `agent.name` → Intune/Entra device record in a dashboard enrichment. For alerting purposes, a username-prefix match (`cadet*`) covers most K-12 deployments where the local profile name matches the email prefix.

## Know Your Environment

- The agent sees the **local username** (the logon session user), not the Entra email — the rule must match on `syscheck.path`, which contains `C:\Users\<localname>\...`, not an email address.
- If your student profiles use a different prefix than `cadet`, adjust the PCRE2 pattern accordingly (`student`, `stu-`, `s-`, etc.).
- Browser caches under `AppData\Local\Google\Chrome\User Data` and `AppData\Local\Microsoft\Edge\User Data` generate constant FIM events — exclude them with `<ignore>` entries or keep `realtime` scoped narrowly and rely on the scheduled wildcard scan for broader coverage.
