# Public Malware-Hash Feeds for Wazuh CDB Detection

Session research note: authoritative pages checked 2026-07-31 UTC. This reference complements the general FIM deployment guidance; it is not a substitute for checking the installed Wazuh release and the live feed terms.

## Wazuh contract

Authoritative pages:

- CDB syntax and loading: https://documentation.wazuh.com/current/user-manual/ruleset/cdb-list.html
- `<ruleset>` reference: https://documentation.wazuh.com/current/user-manual/reference/ossec-conf/ruleset.html
- Official hash-malware use case: https://documentation.wazuh.com/current/user-manual/capabilities/malware-detection/cdb-lists-threat-intelligence.html
- FIM settings: https://documentation.wazuh.com/current/user-manual/capabilities/file-integrity/basic-settings.html
- FIM fields/custom rules: https://documentation.wazuh.com/current/user-manual/capabilities/file-integrity/creating-custom-fim-rules.html

Exact list contract:

```text
<unique-key>:
<unique-key>:<optional-value>
```

The file is plain text, keys must be unique, values may repeat, and the colon is required. Hash lists belong under `/var/ossec/etc/lists/`. Register the extensionless relative path in `/var/ossec/etc/ossec.conf`:

```xml
<ruleset>
  <list>etc/lists/malware-hashes</list>
</ruleset>
```

A custom rule must perform the lookup. The official example uses `<if_sid>554, 550</if_sid>` and `<list field="md5" lookup="match_key"> etc/lists/malware-hashes </list>`, with the list also registered in `ossec.conf`. Do not assume a list alone alerts.

The manager builds/loads CDB lists when the analysis engine starts. The official docs therefore require restarting `wazuh-manager` after adding or modifying a CDB list. FIM configuration is separate: `check_all="yes"` records MD5, SHA-1, and SHA-256; `realtime="yes"` provides continuous monitoring for supported directories.

Field caution: the current FIM field reference documents `md5_after`, `sha1_after`, and `sha256_after` as post-change fields inside `syscheck` events, while the malware example uses `md5`. Resolve this on the target release with a representative event and `wazuh-logtest`; a rule aimed at the wrong field can load successfully but never match.

## MalwareBazaar / abuse.ch

Primary official URLs:

- MalwareBazaar API docs: https://bazaar.abuse.ch/api/
- MalwareBazaar exports: https://bazaar.abuse.ch/export/
- Authentication portal: https://auth.abuse.ch/
- MalwareBazaar FAQ: https://bazaar.abuse.ch/faq/
- abuse.ch terms: https://abuse.ch/terms-of-use/

Current documented behavior:

- Community API and exports require an Auth-Key.
- Export page documents CSV and plain-text hash exports.
- Recent additions cover the last 48 hours and are generated every 5 minutes; do not fetch them more often than every 5 minutes.
- Full dumps are generated hourly; do not fetch them more often than hourly.
- The documented export URL pattern is `https://mb-api.abuse.ch/v2/files/exports/YOUR-AUTH-KEY-HERE/recent.csv`.
- The API page documents hash queries, recent detections, recent additions, and hourly/daily malware batches.
- The FAQ documents a separate limit of 2,000 malware sample downloads per IP/day and recommends hourly/daily exports for bulk sample acquisition. This is not a promise of an unlimited metadata-query rate.
- abuse.ch terms state authenticated access, fair-use/query-volume limits, possible paid subscription requirements for commercial/for-profit use, and possible restriction/revocation for excessive use. Do not infer a permissive software license from “free of charge”; obtain legal/organizational approval for intended use.

The authenticated export must still be transformed into Wazuh CDB syntax. Do not assume CSV or plain text is already `hash:` format. Never download samples merely to obtain hashes.

## Other abuse.ch sources

- ThreatFox API: https://threatfox.abuse.ch/api/
  - Requires Auth-Key and returns JSON IOC records.
  - It supports searching by file hash, but its general feed is mixed IOC data, not a direct Wazuh hash list.
  - Current docs state IOCs older than six months are expired from API/export to reduce false positives.
  - A parser must select file-hash IOC types and define retention semantics before generating CDB entries.
- URLhaus API: https://urlhaus.abuse.ch/api/
  - Primarily malicious URL/domain and payload intelligence, with CSV/JSON exports and other feed types.
  - It is not a direct file-hash feed for this use case.
- abuse.ch platform overview: https://abuse.ch/

## Safe refresh design

1. Fetch with the Auth-Key from a protected secret store/file; avoid putting it in shell history, process arguments, proxy logs, or verbose output.
2. Use a temporary file outside the active list path.
3. Verify HTTP status, content type/shape, authentication response, non-empty content, expected columns/fields, hash syntax, duplicate rate, and record-count delta against the last successful feed.
4. Normalize to lowercase canonical hashes and emit `hash:` or `hash:family/source`; preserve source metadata separately if values would make matching/maintenance awkward.
5. Write a versioned candidate, retain the prior known-good file, and atomically rename only after validation.
6. Restart the Wazuh manager in a controlled window, accounting for cluster topology; do not assume a list change is hot-reloaded.
7. Run `wazuh-logtest` with a representative FIM JSON event, verify the intended rule and field, and monitor manager logs/alert counts.
8. Record source, retrieval time, feed coverage, parser version, count, hash algorithms, and failure/staleness status. On failure, keep the last known-good list and alert instead of replacing it with an empty list.

## Live recent.csv schema — VERIFIED 2026-08-11 (ground truth)

Do NOT build a CDB parser assuming MalwareBazaar `recent.csv` is a bare,
unquoted, comma-only-separated CSV. The live authenticated export is
**quoted-CSV with a comment header**:

- File starts with `#` comment lines; the column labels live in ONE comment
  line starting `# "first_seen_utc","sha256_hash",...` — NOT a bare header row.
- Each data field is double-quoted and fields are separated by `", "` (comma+space):
  `"2026-08-11 14:54:43", "40aa...f3", "d557...", ...`
- Empty/unknown field values appear as the literal quoted `"n/a"`.
- Column order (by label): first_seen_utc, sha256_hash, md5_hash, sha1_hash,
  reporter, file_name, file_type_guess, mime_type, signature, clamav,
  vtpercent, imphash, ssdeep, tlsh.
- Because fields are quoted, naive `awk -F,` field-splitting breaks on the
  spaces/quotes; use a quote-aware parser (small awk state machine) and map
  column positions from the comment line, not from a hardcoded index.
- For Wazuh CDB, emit each row's sha256/md5/sha1 as separate `hash:` keys
  (lowercase); skip `"n/a"` values and validate lengths (md5=32, sha1=40,
  sha256=64 hex).
- The Auth-Key header (`Auth-Key: <key>`) works against
  `https://mb-api.abuse.ch/v2/files/exports/<KEY>/recent.csv` (HTTP 200).
- **Pitfall:** a parser built and fixture-tested against an *invented* bare-CSV
  schema will silently REJECT the real feed. Always validate against a live
  capture (or a ground-truth fixture saved from one) before shipping. Capture a
  small real export once and commit it as a fixture.

## Operational risks

- Exact hashes miss repacked/modified and unknown malware.
- Public/community feeds can be stale, wrong, or overly broad; use allowlisting and triage.
- Large lists affect disk, memory, load time, and restart duration; measure before selecting full-history exports.
- Partial downloads, login pages, error JSON, rate limiting, endpoint changes, or terms changes can silently poison detection unless explicitly rejected.
- Public feed licensing/use terms are distinct from data format; commercial deployment may need a paid abuse.ch arrangement.
- The exact installed Wazuh version, manager topology, authenticated export filename/schema, current feed size, and exact SHA-256 rule field remain deployment-specific and must be validated before implementation.

## Auth-Key acquisition (verified 2026-08-11 against live auth.abuse.ch + API docs)

- abuse.ch authentication is now **OAuth-only** (`https://auth.abuse.ch`): sign in with **Google, GitHub, X, or LinkedIn**. There is no username/password or email-verification flow — accepting the Terms/Privacy/Cookie policies is done *by authenticating* (the auth page states this explicitly). After signing in, the Auth-Key is available at `https://bazaar.abuse.ch/account/`.
- The auth page carries a service-update banner: abuse.ch now **enforces fair-use rate limits** — accounts with unusually high query volume may be temporarily limited for up to **72 hours**, and repeated abuse can lead to longer-term restriction. Design fetch cadence well under the documented floors (recent ≤ every 5 min, full dump ≤ hourly); a cron at hourly for recent is safely inside.
- The API docs' Terms section: the community API is free under "fair use principles"; **commercial/for-profit use "may require a paid subscription"** for the enhanced commercial API. Non-profit K-12 education use is the intended free tier, but record this licensing note in any deployment doc.
- **Orchestrator/agent boundary:** do NOT register for the account on the user's behalf. Registering is an identity-binding, ToS-accepting, credential-producing action only the user can perform; an agent cannot consent or receive the verification. Hand the user the exact steps (~2 min) and build the script so the Auth-Key is a runtime input (secret store/arg), not a build-time dependency.
