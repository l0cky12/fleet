# Tuning or Suppressing an Alert (local_rules.xml)

Workflow for "this alert is noise, make it stop" on the NOMMA manager.

## 0. Triage first, edit second

Only suppress what you have explained from the alert body (source image, target image, scriptblock text, path). Every suppression rule gets a description naming the mechanism and the assessment (e.g. "vendor behaviour, informational") so the next reader does not have to re-derive it.

## 1. Check whether a suppressor already exists before writing one

```bash
sudo grep -rn '<if_sid>92910</if_sid>' /var/ossec/etc/rules/
sudo grep -rn 'ServiceShell' /var/ossec/etc/rules/
```

Grep the whole rules directory, not just `local_rules.xml`. A suppressor added in an earlier session usually already covers the event; the correct action is then **delete the older stricter rule**, not add a second overlapping one. Two children of the same parent that both match an event is the most common defect found here.

## 2. Pick a rule ID by grep, never from memory or a previous chat

```bash
sudo grep -rhoE 'id="[0-9]{6}"' /var/ossec/etc/rules/ | sort -u | awk -F'"' '$2>=100230 && $2<=100300'
```

Local namespace: 1050xx in `local_rules.xml`, 1002xx used by the nomma suppression group. A claimed-free ID that is actually taken produces `Rule ID '1002xx' is duplicated. Only the first occurrence will be considered.` and the second rule silently never loads.

## 3. Pick the suppression level by intent

| Intent | Rule | Effect |
|---|---|---|
| Gone completely | `level="0"` | No alert record at all, not searchable |
| Keep the record, stop the email | `level="3"` + `<options>no_email_alert</options><options>no_full_log</options>` | In the index/alerts.json, never emailed |
| Downgrade but still alert | `level="6"`-`9` | Lowers severity, still notifies |

Match the child on the accessing process for Sysmon EventID 10 (`win.eventdata.sourceImage`), the image for EventID 11 (`win.eventdata.image`), the target path for file events (`win.eventdata.targetFilename`). Anchor with `type="pcre2"` and a full path, not a bare filename.

**First matching child wins.** If a `level="0"` rule and a `level="3"` rule both match the same event, whichever loads first decides; the user gets full silence when they asked for a recorded downgrade. Delete the loser.

## 4. Validate without xmllint

`xmllint` cannot validate this ruleset: `local_rules.xml` deliberately holds multiple top-level `<group>` blocks, libxml2 allows one root, so it always reports `Extra content at the end of the document` at the first extra group. That error is not a rules problem. Wazuh's own os_xml parser accepts the file.

Validate by loading it:

```bash
sudo cp /var/ossec/etc/rules/local_rules.xml /var/ossec/etc/rules/local_rules.xml.bak-$(date +%Y%m%d)
sudo systemctl restart wazuh-manager
sudo grep -c 'id="1002xx"' /var/ossec/etc/rules/local_rules.xml     # expect exactly 1
sudo tail -40 /var/ossec/logs/ossec.log | grep -iE 'duplicate|ignored|error|invalid'
```

Always back up before editing; earlier changes to this file are hard to reconstruct from the dashboard.

## 5. Verify a Windows/Sysmon rule with live traffic, not wazuh-logtest

Pasting raw Eventchannel XML (`<Event xmlns="...">`) into `wazuh-logtest` ends in `Phase 2: Completed decoding. No decoder matched.` — the eventchannel decode path is not exercised there, so no rule runs and the test neither confirms nor denies the change. Treat that output as an untested change.

Verify against real events:

```bash
sudo tail -f /var/ossec/logs/alerts/alerts.json | grep -oE '"id": ?"?(92910|101291|1002xx)'
```

`wazuh-logtest` is still useful for JSON/cloud log sources (Entra, M365, Azure) where the decoder is a normal log decoder — feed it the JSON line and read the rule id back.

## 6. Read the warnings the startup prints

- `Rule ID 'X' is duplicated` -> a second definition exists; only the first loads.
- `Group '...' was not found. Invalid 'if_group'` / `Signature ID '...' was not found` -> that rule is dead in production, including any correlation rule hanging off it. Report these; they are usually stale group names left after a ruleset cleanup.
- `List 'network-allowlist.cdb' could not be loaded` -> CDB list missing or not yet built; every rule referencing it is ignored.
- `Agent key already in use: agent ID 'NNN'` -> duplicate agent keys (cloned image or re-registration), unrelated to the ruleset change but worth a separate follow-up.
- `wazuh-db: ERROR: ... OS_SendSecureTCP(53): Broken pipe` -> normal noise during a manager restart.

## Reporting shape

Lead with "did it work". If the change is not verified, say so in the first line and name what proves it. Separate the ruleset verdict from unrelated warnings found in the same log dump, and list the cleanup the user still owes (stale duplicate block, delete-me rule, dead groups) as numbered commands.
