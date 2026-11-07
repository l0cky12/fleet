# Keyless Threat-Intel CDB Feeds (NOMMA Phase 2)

When the NOMMA SOC Phase-2 plan (abuse.ch threat intel) hits "cannot use abuse.ch for
API keys," decompose by feed instead of rewriting the whole plan:

| Feed | Endpoint | Auth needed? |
|---|---|---|
| Feodo Tracker C2 IP blocklist | `https://feodotracker.abuse.ch/downloads/ipblocklist_recommended.txt` | NO — plaintext public download |
| URLhaus malware domains | public export (no key) | NO |
| ThreatFox IOCs | API | **YES — free Auth-Key from auth.abuse.ch, 401/403 without it** |

Only ThreatFox forces the account/key. Feodo + URLhaus are keyless public downloads and
stay in the plan unchanged; replace/drop only the ThreatFox leg.

## Phase-2 plan facts (verified against session history, not re-probed)

- Runbook: `/home/liam/Projects/nomma-wazuh-soc/part2-threat-intel.md`
- One updater script: `/usr/local/bin/update-abusech.sh` (chmod 750, root:root), cron every 30 min
- Three CDB lists in `/var/ossec/etc/lists/`: `feodo-c2`, `urlhaus-dom`, `threatfox-ioc`
  (chown root:wazuh, chmod 640 after populate)
- Rules 104000+ in `0990-nomma-threat-intel.xml`, MITRE-tagged
- First rung before anything: `curl -s https://feodotracker.abuse.ch/downloads/ipblocklist_recommended.txt | head -3` — expect IPs; HTML/nothing => fix DNS/proxy path first
- Parent-ID grep (§4.2) BEFORE deploying rules: 61200/61100 parents are approximations — grep the real Umbrella event parent IDs first
- 1-day soak after apply; rules are noisy by nature, tune against the noise floor

## Soak discipline (why the 24h wait is real)

Three reasons the runbook gates on a 1-day soak: (1) Stage-1 suppression + vuln-module
fixes just changed the alert stream — need the new normal before layering intel rules;
(2) threat-intel CDB matches fire on ANY hit (benign collisions possible); (3) tuning
decisions (severity per feed, which list earns L12 vs L10) need a noise floor. The soak
is a one-shot measurement dependency, not a permanent wait — scripts/lists/rules can be
prepared during it, applied after.

## Alternatives already researched (keyless path)

- MalwareBazaar full history needs Auth-Key, but the public `bazaar.abuse.ch/export/csv/recent/`
  (+ txt/md5|sha1|sha256 exports) gives the last ~48h keylessly — see
  `references/malwarebazaar-keyless-feed.md` for the parser-compatible endpoint.
- VirusTotal stays OUT (locked decision: no VT, no Google Workspace in the SOC build).
  Keyless replacement candidates for the ThreatFox IOC leg (if any) get validated on the
  live manager before being written into the runbook — do not invent a feed.
