# CDB lists and IOC feeds

## Design rules

- CDB keys are exact-match strings. Domains, IPs, account names, process paths fit. Hashes and CIDR ranges do NOT: a `1.2.3.0/24` key only ever matches the literal string, and multi-million hash datasets blow the in-memory table. Hashes belong in the VirusTotal integration; ranges belong in decoders with geoip or the firewall.
- A compiled `.cdb` only rebuilds via `ossec-makelists` at manager start. If a cron job refreshes only the `.txt` source, the live list silently goes stale; the script must run `ossec-makelists` and restart the manager (or the config must reference the `.txt` path).
- Rule consumption: `<list field="<decoded>" lookup="match_key">etc/lists/<name></list>` inside a rule; `negate="yes"` turns it into an allowlist. There is no `datalist_path` attribute.
- Allowlist value maps only pay if the decoded field actually reaches the manager. A phishing-domain list with only Windows eventlog input is dead weight; it needs DNS (Sysmon 22) or proxy URL fields.

## Emptiness diagnostics (manager side)

- Never judge a CDB list by `wc -l` or `grep ':'` on the compiled `.cdb`. It is a binary constant-database (header, hash tables, packed records) and legitimately contains few or no newline/colon bytes when fully populated. `0` there means wrong file, not empty list.
- Check the `.txt` source: `wc -l`, `grep -c ':'`, `head -5`, and mtime vs the cron schedule.
- Confirm load state: `grep -iE '<listname>|cdb list|Invalid CDB' /var/ossec/logs/ossec.log`, compared against the last `Started` line of the manager.
- Populated `.txt` + stale `.cdb` → `sudo /var/ossec/bin/ossec-makelists` + `sudo systemctl restart wazuh-manager`, then re-check the load line.

## abuse.ch / IOC feed pipeline

**Verified 2026-11-03 endpoint reality (probed live from an external host).** Do not trust stale docs or old scripts; this is what URLhaus actually answers today:

- **All keyless `urlhaus.abuse.ch/downloads/*` paths are 410 Gone** (`text/`, `csv/`, everything). Any cron script still pointed there (including the pattern used by urlhaus-filter-style consumers) is dead and fills nothing. Verify before every new guide.
- **v2 API key placement is the URL path, not a header**: `https://urlhaus-api.abuse.ch/v2/{dataset}/exports/{AUTH-KEY}/{recent|full}.csv`. The `Auth-Key:` HTTP header pattern is the **v1** API, which routes auth before endpoint matching and returns 401 on every path, making it useless for path discovery.
- **Only one v2 dataset exists: `files`** (malware payload hashes). `/v2/urls/...` and `/v2/domains/...` return 404 even with a valid key. The `files` CSV columns (whether it carries a usable URL/domain column) must be confirmed against a real account; it is not a guaranteed domain feed.
- **Route-existence probe that works against v2**: request the candidate path with a deliberately invalid key. `401` (auth reached) = the route exists; `404` = the route does not exist. This distinguishes a wrong path from a dead credential.
- abuse.ch dataset downloads still require a free Auth-Key (register at auth.abuse.ch). Key is read from a file (`/etc/wazuh-abusech.key`, mode 600), never echoed into chat: Liam has pasted API keys into terminal sessions before; treat every key that appears in a pasted transcript as compromised and tell him to rotate it at auth.abuse.ch.
- Plain `curl` without `--fail` writes the error page or an empty body and still exits 0, which is exactly how a list empties without a log line. Harden every feed script the same way:
  1. Fetch to a temp file.
  2. Validate non-empty AND parseable (grep for the expected key format; >= 100 lines is a good floor for domain dumps).
  3. `mv` into place only then; never truncate a good list with an empty upstream.
  4. `exit 1` and log a count when zero entries were written, and alert on that failure.
  5. Run `ossec-makelists` and restart the manager on every successful refresh, or the live list goes stale.
- **Verified keyless domain fallback when abuse.ch is unusable: Phishing Army.** `https://phishing.army/download/phishing_army_blocklist.txt` returns HTTP 200 with ~150k exact-match domain keys (comment lines start with `#`, strip them). Caveat: 150k entries is a heavy in-memory CDB; fine on a decent manager, but prefer a smaller exact-match feed when one exists.
- Beyond C2 IPs, the gap that matters is delivery-stage domains: URLhaus malware-distribution domains are exact-match CDB-shaped keys and pair with DNS-query rules (Sysmon 22). Do not re-add what already runs; check the existing list's source mtime first.
