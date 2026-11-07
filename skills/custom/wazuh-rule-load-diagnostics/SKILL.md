---
name: wazuh-rule-load-diagnostics
description: Use when Wazuh rules report Signature ID not found.
---

# Wazuh rule load diagnostics

Symptom: `Signature ID 'X' was not found and will be ignored in the 'if_sid' option of rule 'Y'`, followed by `Empty 'if_sid' value. Rule 'Y' will be ignored.` Parent may exist on disk with valid XML.

## Ground truths (verified on NOMMA manager, 4.14.8)

- All rule files from every `<rule_dir>` load as ONE sequence sorted by basename. A child's `if_sid`/`if_group` parent must already be loaded — i.e. the child's filename must sort AFTER the parent's file, across dirs. `local_rules.xml` works because `l` sorts after numeric names; a new `0911-*.xml` referencing parents in `0915-*.xml` silently loses every reference.
- `if_group` against an unknown group produces warning 7610 and the rule is dropped; unknown `if_sid` produces 7617 + 7619.
- Duplicate IDs: 7612, first occurrence wins.
- `analysisd -t` validates the full ruleset; don't grep for IDs with a 6-digit regex when IDs are 5 digits (produced a false "0 == fixed").
- `wazuh-logtest` cannot decode Windows eventchannel XML; use syslog-format lines (`sshd`, `ossec: output: ...`) for end-to-end checks.
- Copying a rule file from `ruleset/rules` to `etc/rules` does NOT change registration behaviour if content is the blocker; sort position does.

## Procedure

1. Snapshot the warning set before touching anything, plus the targeted count:
   `sudo /var/ossec/bin/wazuh-analysisd -t 2>&1 | grep -E 'WARNING|ERROR' | sed -E 's|^[0-9/]+ [0-9:]+ ||' | sort -u > /tmp/wz-before.txt`
   `sudo /var/ossec/bin/wazuh-analysisd -t 2>&1 | grep -cE "Signature ID '(<ids>)'"` — baseline count.
2. Locate parents: `sudo grep -rn 'id="<parent>"' /var/ossec/ruleset/rules/ /var/ossec/etc/rules/`.
3. Compare basename sort order of parent file vs child file; earlier child = root cause. Fix by renaming children to sort last (`zzz-*`) — no content edit needed.
4. Re-run step 1 into `/tmp/wz-after.txt` and `diff` them. The fix is proven when the target 7617/7619 lines vanish, not when the warning count reaches zero — unrelated group/list warnings remain.
5. `wazuh-logtest < /tmp/ruletest.txt` for behaviour, then restart + `tail ossec.log | grep -iE 'duplicate|ignored|error'`.

### Bisect when the culprit is not obvious

Confirm by removal, not by re-reading the XML:

1. `sudo mv /var/ossec/etc/rules/<new files> /root/ruletest-staging/`, then run the targeted count for the missing parents. Count 0 = the files are not the trigger; look at what else changed (gutted stub, renamed file, stray copy left in `etc/rules`).
2. Count still nonzero = a removed file is the trigger. Restore them one at a time, re-counting after each, until the count jumps.

## Pitfalls

- Empty `<group>` in a file = fatal `Group 'group' without any rule`; the load aborts mid-directory. A stub file needs at least one real rule — give it a level-0 placeholder whose ID you verify unused first, and expect a 7612 duplicate warning if a live file already owns that ID.
- One early-sorting file makes many unrelated parents look corrupt: the cascade names parents from several different files that all registered fine before it arrived. Treat a multi-file cascade as ONE load-order bug, not N broken files.
- `wazuh-logtest` prints every pre-existing group/list warning before the results, so a fully fixed run still shows dozens of lines. Judge by absence of the target IDs, never by "it still prints warnings".
- xmllint reports "extra content at the end" on local_rules.xml with multiple top-level groups — that layout is legal.
- Never restart until the -t count is 0; a restart rolls the broken load into production.
- Renumber placeholders by grepping used IDs first: `grep -rhoE 'id="1003[0-9]{2}"' /var/ossec/etc/rules/*.xml | sort -u`.
