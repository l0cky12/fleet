# 0913 Hash-Match Rule Reality + Offline Verification (committed NOMMA artifacts)

Session-specific ground truth from verifying the Deploy-Wazuh-At-NOMMA repo
(2026-08-17). Read the committed files — generic Wazuh CDB docs and task
briefs both paraphrase them incorrectly.

## Actual 0913 rule levels / MITRE (commit as-written)

- CDB hash-match **102100/102101/102102** = **level 12**, MITRE
  **T1204 (execution) + T1027 (defense-evasion)**. NOT T1195/T1554 on the
  hash-match itself.
- T1195/T1554 live on: FIM hash-change **102020 (level 10)** and
  system-binary **102025 and 102110 (both level 15)**.
- T1204.002 is on FIM **102045** (executable added to monitored dir).
- Persistence/startup hash-match **102120 (L14, T1547.001)**; user-writable
  path **102130 (L12, T1204/T1105)**; correlations **102160 (L16)**,
  **102170 (L15)**.
- Feed-health rules live in the SAME 0913 file: **102150** (action
  `rebuilt|added`, level **3**, info), **102151** (action `error`, level **10**),
  both gated on decoder `nomma-ioc-update`.
- 0913 is `if_sid`-gated on FIM parents **102000** (`if_sid 550`) / **102001**
  (`if_sid 553,554,596,597,598,716,717`) from `0912-nomma-fim-hash.xml`.
  CDB match = `<list field="syscheck.<alg>_after" lookup="match_key">etc/lists/malware-hashes</list>`
  plus a non-empty `\.+` field regex.

## Offline verification when wazuh-logtest is NOT available

`/var/ossec/bin/wazuh-logtest` exists only on a manager host. On a non-manager
VM you can still statically validate (read-only):

1. XML well-formedness (no xmllint needed):
   `python3 -c "import xml.etree.ElementTree as ET; ET.parse(FILE)"`
2. Decoder regex — **critical gotcha**: Wazuh decoders are **PCRE2**, where the
   POSIX class `[[:space:]]` is valid. **Python `re` does NOT support POSIX
   classes**, so a naive `re.match` against a healthy `NOMMA_IOC_UPDATE|...`
   line returns NO and falsely looks like a broken decoder. Emulate PCRE2 by
   substituting `\s` for `[:space:]`:
   `^NOMMA_IOC_UPDATE\|([^|]+)\|([^|]+)\|([^|]+)\|(\d+)\|([^|\s]+)$`
   → healthy rebuilt/added/error lines MATCH and split correctly; a non-digit
   count and a missing `NOMMA_IOC_UPDATE` prefix are correctly rejected.

Be explicit in any report that live checks (live CDB size, IOC audit log, cron,
auth-key perms, ossec.conf, wazuh-logtest, alerts.json, dashboard) still need a
working route to the manager — never claim live success without it.

## CDB scaffold vs live list — EICAR pitfall + "--apply ran?" heuristic

- The committed `wazuh/allowlists/malware-hashes.cdb` is **test scaffolding**:
  `#` header comments plus only 3 active rows (EICAR MD5/SHA1/SHA256), the rest
  commented template entries. Test matrices assume canonical EICAR hashes.
- **Verify canonical EICAR hashes in any test CDB.** In the committed NOMMA file
  the **SHA256 entry is typo'd**: `131f95c5...` vs the canonical
  `275a021bbfb6489e54d471899f7db9d1663fc695ec2fe2a2c4538aabf651fd0f`
  (MD5 `44d88612fea8a8f36de82e1278abb02f` and SHA1
  `275a021bbfb6489e54d471899f7db9d4f9b5b7e9` were correct). A real EICAR's
  MD5/SHA1 still match, but the SHA256 rule (102102) fails against such a list.
- **Heuristic for whether the live pipeline was ever populated:** the live list
  at `/var/ossec/etc/lists/malware-hashes` has ~3 lines (unreplaced scaffolding)
  if `--apply` was never run, versus thousands of `hash:family:source:date` rows
  if the feed was ever ingested (each feed row yields up to 3 keys). Treat a
  ~3-line live list as "feed never ingested," not "pipeline verified."
