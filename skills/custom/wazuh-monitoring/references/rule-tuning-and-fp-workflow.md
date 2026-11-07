# Wazuh Custom Rule Tuning and False-Positive Workflow

Turning a pile of repeat alert emails into decided rule changes: verdicts, downgrade-vs-suppress,
ID hygiene, validation, and file layout.

## 1. Evidence before verdict

Group alerts by rule id + agent + source process, then read the raw event fields (SourceImage,
TargetImage, GrantedAccess, ScriptBlock text, ImageLoaded, signature status, user). Deduplicate
identical repeats but keep counts — 15 copies of one mechanism is one decision, not 15.

Call false positive only when you can name the mechanism (vendor updater, RMM deployment,
.NET NGen precompile, PowerShell policy probe, read-only access mask). "Looks like our software"
is not a verdict. Access masks are evidence: `0x40`/`0x1410` = query/read-only, `0x1F3FFF`/`0x1FFFFF`
include write rights. Read-only handle acquisition is not injection.

At scale, size the storm before reading anything: the alert mail subject carries
`[Wazuh L<n>] <rule description> on <agent>`, so counting subject prefixes gives rule-family,
host, and per-day counts without opening a message, and the frame of the result tells which alerts
are the story and which are background. Read bodies for one or two messages per family only.
A severity-14 event firing across many hosts inside one hour is a fleet-wide automated operation
(Intune policy refresh, AV signature push, GPO logon script), not many simultaneous compromises;
host-spread at one timestamp is evidence AGAINST incident verdicts, and a genuine multi-host attack
shows a narrowing set of hosts and a credible first hop.

## 1b. Known benign Windows families at NOMMA (name them from the alert email body)

Group by rule id first, then read the payload fields the email embeds; each family has a naming
mechanism that resolves the verdict without a host check:

- **4698 scheduled task created**: benign when the task XML names `\Microsoft\Windows\EnterpriseMgmtNonCritical\<GUID>\Queued Schedule created for queued alerts`
  or `\Microsoft\Windows\EnterpriseMgmt\<GUID>\Retry Schedule created for incomplete session`
  (author `deviceenroller.exe`, creator S-1-5-18 = Intune enrollment) or
  `\SoftLanding\S-1-12-1-<SID>\SoftLandingDeferralTask-{...}` (Windows Soft Landing). Real
  persistence uses unfamiliar task names, non-Microsoft authors, or user-writable paths.
- **4697 service installed**: benign when the name is `CredentialEnrollmentManagerUserSvc_<hex>`
  running `C:\windows\system32\CredentialEnrollmentManager.exe` as LocalSystem — Intune credential
  enrollment. Machine accounts (`HOST$`, `WORKGROUP`, logon `0x3E7`) doing this are the enrollment
  engine, not an attacker; rule 101380 stops evaluating at the image path, so it sees
  "network logon + service creation within 5 min" and emits T1021.002+T1543.002 lateral movement.
- **5007 Defender config changed**: benign when old/new values are `LastMAPSFailureTimeString`
  (cloud lookup hiccup), `DLP Configs\Tag` incrementing, or `ToastOrSsoTrigger` 0x0↔0x1. Tamper is
  protection actually turning off: exclusions added, `DisableAntiSpyware`, real-time disabled.
- **Sysmon 3 "Non-Standard Port" (T1571)**: UDP 5353 from svchost.exe/signed MS apps to
  224.0.0.251 is mDNS discovery, standard on every Windows LAN despite the MITRE-mapped rule name.
  Suspicious is a strange outbound port to a PUBLIC address.
- **92156 VBEUI.DLL**: signed Microsoft VBA component from the Office root path is benign (see the
  section-2 pattern).

Correlation rules like 110050 ("4+ distinct detections in 60 min") count ANY group-tagged feeder
regardless of severity, so benign stacks reach level 14 with zero malicious events. Judge the
payload, not the correlation headline.

## 2. Downgrade, do not delete

Default recommendation is a child rule that keeps logging at a low level with emailing off — not
level 0. Level 0 drops the event entirely and destroys the audit trail; level 3 is the lowest level
that still records. Ask which the user wants before writing a level-0 suppressor.

```xml
<group name="nomma_suppressions_2,">
  <rule id="100260" level="3">
    <if_sid>92910</if_sid>
    <match>Microsoft.Management.Services.IntuneWindowsAgent.exe</match>
    <description>Intune Management Extension accessed Explorer - known benign (SYSTEM)</description>
    <options>no_email_alert</options>
  </rule>
</group>
```

`<if_sid>` scopes it to the parent, `no_email_alert` stops the mail without
changing the level. Caution on `<match>`: it runs OS_Regex against the whole decoded log, and for
eventchannel/Sysmon (JSON-serialized `{"win":{...}}`) that text contains DOUBLED backslashes, so a
single-escaped pattern (XML `VBA7.1\\VBEUI.DLL` = one literal backslash) structurally cannot match
the raw JSON — the child silently never fires while the stock parent keeps alerting at its level.
For Sysmon image events match the decoded field instead with `type="pcre2"` and `\\{1,2}`
backslash handling:

```xml
<rule id="100265" level="3">
  <if_sid>92156</if_sid>
  <field name="win.eventdata.imageLoaded" type="pcre2">(?i)[a-z]:\\{1,2}program files.*microsoft office\\{1,2}root.*vba7\.1\\{1,2}vbeui\.dll$</field>
  <description>Office app loaded signed VBA component from Office VBA7.1 path - benign</description>
  <options>no_email_alert</options>
</rule>
```

Two backslashes in the XML before every `{1,2}`, one before each `.` — the `\\{1,2}` then matches
both the single- and JSON-doubled encodings that appear in production. Prefer `<field>` over
`<match>` whenever the value is a Windows path on an eventchannel rule. Leave noisy-but-plausible cases at level 5 so they stay visible, and note in
the description why the level differs.

## 2b. Correlation parents: children never silence the parent email

Correlation rules (110050, 101380) escalate on their feeder events, so a `no_email_alert` child
of the FEEDER does nothing to the L14/L13 email that still fires from the parent when enough
feeders stack. For a correlation rule that matches by `if_matched_sid`, the proven fix is to
REWRITE the parent rule's own id with `overwrite="yes"`, demote its level (L14 → L9), and add
`<options>no_email_alert</options>` — same id, same if_sid list, email off, still logged. Verify
with `wazuh-logtest` that the test event now lands on the overwritten parent with `mail: 'False'`.

```xml
<rule id="110050" level="9" overwrite="yes">
  <if_group>nomma</if_group>
  <description>Multi-stage attack (4+ distinct detections in 60 min) - email suppressed</description>
  <options>no_email_alert</options>
</rule>
```

For children under a STOCK correlation parent you must not modify, only an exact-match child on
the correlation rule's OWN id can shift the final alert; a child of a feeder still leaves the
parent alert intact. `overwrite="yes"` only applies to the same rule id, never as a suppress-all
switch on unrelated ids.

`<options>` takes ONE value per tag — never comma-separated. `analysisd` does not split the list,
so `<options>no_email_alert,no_log</options>` fails the whole file load with
`Invalid value for element 'options'`; write separate tags (`<options>no_email_alert</options>`
`<options>no_log</options>`) or drop to just the one you need.

## 3. Check coverage before writing a new rule

Grep the parent id across all rule files and read the existing children first — a new suppression
for an image already covered is dead config that hides the real gap:

```bash
grep -rn 'if_sid>92910<' /var/ossec/etc/rules/
```

Discovery first when the parent is unknown: map the event to its rule id from live alerts instead
of guessing — scan `/var/ossec/logs/alerts/alerts.json` in Python for the `eventID` substring and
tally `d['rule']['id']` per correlated event; grep returns only events Wazuh already decided, so
this catches the parent AND how often it fires. Then read the correlation rule definition to learn
its feeder mechanism (`if_sid` list vs `if_group`) BEFORE writing any child rule.

If an existing child already covers the benign case, edit it IN PLACE — swap its match form or
tighten its field line, keep its ID (alert history references it, IDs are stable forever), and add
any loud sibling AFTER it in the same file. A parallel new child of the same parent would never
fire (first match wins) and burns a new ID for the same job.

Also check the reverse: an externally drafted rule set will happily propose new IDs for sources an
existing child already covers. Deduplicate against the live file before pasting anything. When the
drafter is an advisory profile that cannot read the host, require the operator's `cat` of the
TARGET file as an input to the drafting task — a ruleset built against an unseen file will collide
with it, and a 'replace the file wholesale' instruction on a living suppressions file would erase
months of working rules. The correct deliverable shape is a merge of the new rules into the live
file's content.

## 4. First matching child wins

When several children share one `if_sid`, the first match in load order fires and the rest never
run. A level-0 suppressor placed earlier in the file therefore silently beats a later level-3 rule
for the same event — the symptom is "no alert and no log line at all," which reads like the rule
never loaded. When adding a downgrade, grep for existing children of that parent and delete the
contradictory one in the same change.

## 4b. Group-fed correlation rules count level-3 children too

A correlation rule built on `<if_matched_group>nomma</if_matched_group>` counts EVERY level ≥ 1
alert carrying that group — including your level-3 `no_email_alert` downgrade children, which
inherit the parent's groups. Leveling a feeder child to 3 silences the email but does NOT stop the
level-14 correlation email. Only level 0 breaks before the `if_matched_*` state copy in
analysisd, and level 0 destroys the audit trail. So: before designing a suppression, read the
correlation rule's definition (`grep -rn -A14 'id="110050"' /var/ossec/etc/rules/`); if it
matches by `if_matched_group`/`if_group`, detach the noisy feeder by pruning the group from the
FEEDER rule's own block — never by touching the correlation rule or the child levels:

```bash
sudo cp -a FILE{,.bak.$(date +%F_%H%M)}
sudo sed -i -e '/<rule id="101103"/,/<\/rule>/{ s/,nomma,/,/g; s/<group>nomma,/<group>/; s/,nomma<\/group>/<\/group>/; }' FILE
```

Prune scoped to the two rule IDs only — a file-wide `s/nomma,,/` strips unrelated members of
nomma-scoped files. Check every other consumer of the group first
(`grep -rnE 'if_(matched_group|group)>nomma' /var/ossec/etc/rules/`) and read any generic tagger
(level 0/3 classifier with no own match, e.g. the `if_group>nomma` rule in nomma-common.xml): a
level ≥ 5 detector fed by the same group silently narrows on prune; a level-0 tagger just stops
tagging. `if_matched_sid` takes only ONE sid, so it cannot be hand-expanded into a multi-feeder
list — group pruning is the only trail-preserving detach.

## 5. IDs: allocate from a block, verify before writing

Keep existing IDs stable forever (dashboards, filters, and alert history reference them; do not
renumber during a reorganisation). Reserve ranges: suppressions in one block, detections in
another, and never adopt an ID from a proposed rule block or from memory — a hand-picked number
lands on an existing rule often enough to plan for it. Check both rule directories before writing:

```bash
sudo grep -rhoE 'id="1003[0-9]{2}"' /var/ossec/etc/rules/*.xml /var/ossec/ruleset/rules/*.xml | sort -u
```

NOMMA allocation as observed mid-2026: `0902-nomma-malware.xml` owns `100310` (level 12) AND
`100320`-`100323`; the suppressions file itself owns low-`1002xx` (`100210`-`100213`),
`100240`-`100248`, `100260`-`100267`, `100370`-`100373`, `1012xx`, and `105xxx`. Successive
drafted blocks have collided with every one of these. Do not trust a remembered block and never
let a specialist pick IDs against a file it has not seen — read the live file first, always:

```bash
sudo cat /var/ossec/etc/rules/<target-file>            # before ANY drafting pass
sudo grep -rhoE 'id="[0-9]+"' /var/ossec/etc/rules/*.xml | sort -u   # full inventory
```

A suppressions file accumulates rules over months, so the 'obvious' free range inside it is usually
taken. Treat every externally drafted ruleset as a MERGE into the live file, not a wholesale
replacement, and have the operator feed the current file content back before any rewrite.

## 6. Duplicate IDs break the whole load

Two rules with the same id make analysisd ignore the second (or refuse the ruleset); the log says
`Rule ID 'X' is duplicated. Only the first occurrence will be considered`, and the visible effect
is a rule that exists in the file but never fires. Gate every deploy:

```bash
grep -rhoE 'id="[0-9]+"' /var/ossec/etc/rules/*.xml | sort | uniq -d   # must print nothing (see exception below)
```

Exception that is NOT a collision: an `overwrite="yes"` rule deliberately repeats its parent's id
across two files, so the raw grep shows it as a "duplicate" every time. Before chasing one, check
whether one of the two hits carries `overwrite="yes"` (`grep -rn -A2 'id="X"' …`); if so, that
pair is by design and the gate only flags ids that appear twice without overwrite.

## 7. Validation: which tool proves what

- `xmllint --noout` — **not authoritative** on Wazuh rule files. libxml2 allows one root element,
  Wazuh's os_xml parser accepts several top-level `<group>` blocks, so an `Extra content at the end
  of the document` error alone does not prove the file is broken; do not restructure a working file
  to satisfy xmllint. The one genuinely invalid shape is a `<var>` sitting as a SIBLING of `<group>`:
  put variables inside the group, or better inline the regex in the rule. `wazuh-analysisd -t`
  decides, not libxml2.
- `wazuh-logtest` — the authoritative check for syslog/decoded log lines, and for EventChannel when
  the input uses the agent's encoded form (next bullet).
- Windows EventChannel input format: logtest evaluates these only when you paste the single-line
  JSON the modern agent sends for EventChannel events —
  `{"win":{"system":{"providerName":...,"eventID":...},"eventdata":{...}}}`. Pasting a
  record copied out of `alerts.json` (that file holds parsed output, not the input line) returns
  `No decoder matched` or no rule evaluation; it reads like a dead rule but only means the input
  format is wrong. See also the fall-through signal below. Ready fixtures:
  `templates/logtest-eventchannel.jsonl`.
- Fall-through to a catch-all placeholder: when EVERY test event lands on the same generic
  level-0/catch-all rule (or your placeholder rule) regardless of which parent should fire, the
  input is decoding through the wrong path — JSON decodes via the generic `json` decoder with a
  clean Phase 2 field list, but parent rules built on the `win-eventchannel` path need the RAW
  one-line `<Event>` XML so the parent decodes and fires first. A clean Phase 2 decode is not
  proof the parent chain ran; match the input format to the parents' decoder, then re-test.
- Field names: read the Phase 2 decoded field list on the first paste and write the rule against
  what it prints. The eventchannel decoder lower-camels the first letter of each `Data Name` and
  KEEPS internal spaces, so `<Data Name="New Value">` becomes `win.eventdata.new Value` (lowercase
  n, literal space) and a rule matching `win.eventdata.NewValue` silently never fires. PascalCase
  names without spaces (`TaskName`, `ServiceName`) map cleanly to `taskName`/`serviceName`.
- CDB list lookups are NOT loaded by `wazuh-logtest`. A rule keyed on `<list>` cannot be proven
  there and shows up as a silent non-match; validate it after restart against `alerts.json`.
- Live-traffic confirmation when logtest is inconclusive:
  `sudo tail -f /var/ossec/logs/alerts/alerts.json | grep -oE '"id": ?(92910|100244)'`.
- Startup warnings about `if_group`/`if_sid` pointing at groups that do not exist mean those rules
  are silently dead; treat the warning list as part of the review, not noise.
- `sudo /var/ossec/bin/wazuh-analysisd -t 2>&1 | head -80` is the pre-restart gate: it loads the
  on-disk ruleset and emits the same `if_group`/`if_sid`/duplicate warnings logtest does. Run it
  before every restart. Identical warnings from logtest and `-t` prove the defect is in the files,
  not in logtest.
- Never ship a placeholder id in `if_sid`/`if_matched_sid`. A leftover `XXXXX` makes analysisd
  print `Invalid 'if_sid' value: 'XXXXX'. Rule 'N' will be ignored` and the rule is silently dead
  while `-t` still reports overall success — grep the file for `XXXXX` (and any other
  placeholder token) BEFORE running the restart gate.
- Cascade triage: for each `Signature ID 'X' was not found`, locate the defining file with
  `grep -rn 'id="X"' /var/ossec/etc/rules/ /var/ossec/ruleset/rules/`. If every rule from one or two
  files is missing while siblings from the same directory load and fire, the file is not
  registering — copy it into `etc/rules` under a throwaway name and re-run `analysisd -t`; the
  warnings clearing confirms the content is fine and the file's original location is what skips it.
- Never restart the manager "to see if it works". The running manager keeps the previously loaded
  ruleset in memory, so an unreviewed restart is the exact moment a broken ruleset goes live.
- Pre-deploy regex check for field patterns: extract the pattern from the on-disk XML (never from
  memory or hand-typing) and `re.search` it against a real alert value, the value with doubled
  backslashes, and one known-negative path — expecting True, True, False. This catches backslash
escaping that got mangled in transit before the manager is restarted, and it is still worth doing
after logtest because a hand-built fixture can drift from what the decoder really emits.

## 8. File layout once local_rules.xml outgrows itself

Split by decision type, not by topic-per-file: `nomma-suppressions.xml` (everything that lowers or
silences) and `nomma-detections.xml` (everything that raises). Every `.xml` in
`/var/ossec/etc/rules/` loads and `if_sid` resolves across files, so load order only matters for
`overwrite="yes"` — but that is true only for a clean ruleset: a fatal error in one file aborts the
rest of the directory load.

`local_rules.xml` becomes a stub, and the stub must contain **one real rule**. A header comment
plus an empty `<group name="local,"></group>` is fatal — analysisd prints `ERROR: Group 'group'
without any rule` and `Failure to initializing session`. Loading stops mid-directory, so every file
after it alphabetically never registers, and the symptom looks nothing like an XML error: every
child whose parent lived in a later file reports `Signature ID 'X' was not found`. Leave platform
files (`nomma-linux.xml`) alone. Migration is mechanical: cut whole `<group>` blocks, paste
unchanged, keep IDs.

```xml
<group name="local,">
  <rule id="<free id>" level="0">
    <description>NOMMA placeholder - rules live in the suppressions/detections files.</description>
  </rule>
</group>
```

## 9. Deploy runbook

```bash
sudo cp -a /var/ossec/etc/rules/local_rules.xml /var/ossec/etc/rules/local_rules.xml.bak.$(date +%F_%H%M)
sudo install -o root -g wazuh -m 0660 /tmp/nomma-suppressions.xml /var/ossec/etc/rules/nomma-suppressions.xml
sudo grep -rhoE 'id="[0-9]+"' /var/ossec/etc/rules/*.xml | sort | uniq -d   # must print nothing
sudo /var/ossec/bin/wazuh-logtest < templates/ruletest-syslog.txt
sudo /var/ossec/bin/wazuh-analysisd -t 2>&1 | head -80   # must show no new if_group/if_sid/duplicate warnings
sudo systemctl restart wazuh-manager
sudo grep -E 'rules|ERROR|duplicate|ignored' /var/ossec/logs/ossec.log | tail -20
```

Files must be `root:wazuh 0660` or analysisd cannot read them. Treat the two pre-restart checks as
one gate: if either is dirty, the deploy stops there, and only then install anything.

## 10. Inbox labelling

Alert mail from the same sender as printer/toner notices will pick up the alert label from a
sender-only filter. Narrow the Gmail filter to the alert subject prefix instead of widening the
label; otherwise unrelated notices sit in the SIEM triage queue forever.
