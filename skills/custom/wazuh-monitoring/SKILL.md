---
name: wazuh-monitoring
description: Use for Wazuh cloud log sources, custom rules, FIM/syscheck, SCA custom policy authoring, module debug, rootcheck rule 510 triage, powershell 4104/rule-91822 Defender false positive triage, vulnerability-detector CVE alert suppression, custom rule downgrade/suppression workflow with duplicate-ID and logtest pitfalls, dashboard service diagnostics (ERR_CONNECTION_REFUSED, "not ready yet"), indexer health checks, startup troubleshooting.
---

# Wazuh Monitoring

Custom-rule tuning and false-positive workflow (downgrade-vs-suppress, first-match child ordering, ID collisions, what logtest actually proves, suppression/detection file split): see `references/rule-tuning-and-fp-workflow.md`. Email alert routing by level (multiple `email_alerts` blocks, minimum-threshold overlap, Gmail split): `references/email-alert-routing.md`. Standard syslog-format logtest fixture: `templates/ruletest-syslog.txt`; EventChannel fixtures in the agent's single-line JSON form: `templates/logtest-eventchannel.jsonl`. CDB list design, emptiness diagnostics, and abuse.ch/IOC feed hardening: `references/cdb-lists-and-ioc-feeds.md`.

**Never leave an empty `<group></group>` in any file under `/var/ossec/etc/rules/`.** An "empty" placeholder group (header comment only, no `<rule>`) makes analysisd emit `ERROR: Group 'group' without any rule` and abort ruleset loading mid-alphabet — every file after it in the directory never loads, so all children whose `if_sid` points into those files report `Signature ID 'NNNNN' was not found ... Rule will be ignored` and logtest exits with `Failure to initializing session` without testing anything. A stub local_rules.xml must hold at least one real (level 0) rule. Diagnosis order when parents suddenly go "not found" after an edit: fix the stub, re-run logtest, and confirm the cascade disappears before restarting wazuh-manager.

Configure <mark style="background:#ff6b6b;color:#000">Wazuh on-prem monitoring integrations</mark> — cloud log sources, custom rules/decoders, module troubleshooting, and dashboard views. Covers the recurring pattern of integrating external log sources (Azure/Entra ID, Office 365, AWS, etc.) into a Wazuh manager and tuning alerts.

**Audience for false-positive triage:** Write analysis for a sysadmin who is not a security expert. Use concrete field matches (path, event ID, ETW provider) over behavioral analysis. Give copy-paste dashboard queries and suppression rules. Avoid security jargon when a path-based check suffices.

**Changing a rule (suppressing, downgrading, validating the file):** follow `references/rule-suppression-tuning.md` — grep for an existing suppressor and a free ID before writing one, choose level 0 vs level 3 + `no_email_alert` by intent, never validate this file with xmllint (multiple `<group>` roots are by design), and verify Sysmon rule changes against `alerts.json`, not `wazuh-logtest`.

**Keep answers short.** Liam stops reading long walls of text ("This text is way too long. Shorten it down"). Lead with what to do, then the checks; every command in a copy-paste block; cut explanation to the minimum that lets a non-security-expert sysadmin act. Approximation == a recap; cutting an established step to save words is fine when the runbook file already holds it.

**Commands containing URLs get mangled by chat paste.** When Liam copies a command block that embeds a raw URL (especially one with a `$` variable beside it), his terminal receives `@url:` + a preview token instead of the URL, and the command silently fails with a bogus request. Verified failure path: `curl ... "https://host/api/$KEY/..."` pastes as `"@url:`https://host/api/$`{KEY}/..."`. Mitigation: keep the URL out of the var-expansion line where removable, or tell him to type the URL by hand, or give a typing-free path (script file, heredoc). If a report comes back with `@url:` in the pasted command, re-read the failure as a paste artifact, not an API answer.

## When to Use

- User needs to add a new cloud log source to an existing Wazuh manager (including Cisco Umbrella via S3)
- User needs custom rules/decoders for specific detection scenarios
- User needs <mark style="background:#ffd43b;color:#000">File Integrity Monitoring (FIM/syscheck)</mark> for hash-based malware detection
- User needs to monitor system binaries, startup paths, or config files for unauthorized changes
- User needs SCA (Security Configuration Assessment) custom policies — CIS benchmark auditing on Windows Intune-managed devices, custom compliance checks against registry/command state
- User needs to configure FIM on both Linux managers and Windows agents
- User needs to monitor Docker containers / container activity on a Linux Docker host (docker-listener wodle)
- User reports module errors (auth failures, Bad Request, 403, timeouts)
- User asks where logs appear in the dashboard
- User needs to edit `ossec.conf` or `local_rules.xml`
- User sees "Wazuh dashboard server is not ready yet" or ERR_CONNECTION_REFUSED when accessing the dashboard — dashboard-to-indexer connectivity or indexer health issue
- User reports the Wazuh dashboard is slow to load, login hangs, pages time out (dashboard is up but slow — **not** `ERR_CONNECTION_REFUSED` or `"not ready yet"`, which are a separate down-state class) — see `references/dashboard-performance-diagnosis.md`
- Wazuh dashboard returns 500/400 on security role/role-mapping save (SSO setup)
- Wazuh manager fails to start with `Invalid element in the configuration: 'disabled'`
- User needs to configure SAML SSO (Google Workspace, Entra ID, etc.)
- **User sees rootcheck rule 510 alerts** — trojan detection, NTFS ADS, hidden files — see `references/rootcheck-rule510-triage.md`
- **User sees PowerShell Event 4104 / rule 91822 alerts** — Defender ATP DataCollection script, Invoke-Command FP — see `references/powershell-4104-triage.md`
- **User needs to upgrade Wazuh (manager/indexer/dashboard/agents) or reset the admin/dashboard password** — see Upgrade & Password Management below and `references/upgrade-and-password-management.md`
- **User asks to explain their Wazuh alert emails (batch)** — see Alert Batch Triage above (`### 0.`)
- **User wants to harden or verify suppression rules against attacker abuse** — see `references/suppression-abuse-hardening.md`: keyword→anchored-match hardening, level 0→3 re-leveling, `\\{1,2}` Sysmon backslash encoding, independent verification against real alert corpus, and correlation rule tuning vs blanket suppression.

### 0. Alert Batch Triage (user asks 'explain my Wazuh alerts')

When the user asks to explain a batch of Wazuh alert emails they've received, follow this order instead of jumping to module config:

1. **Check prior work first** — `session_search(query='wazuh', after='7d')` to find any prior classification of the same alerts. If found, scroll into the session and recover the existing classification rather than re-reading the same emails from Gmail. A recovery pattern that avoids re-requesting the full spillover: `python3 -c "import json; d=json.load(open('/path/to/spillover/file.txt')); [(print('='*20,m['id'],m['role'],len(m.get('content',''))), print(m['content'][:4000])) for m in d['messages'] if isinstance(m.get('content'),str) and len(m['content'])>800]` — this extracts only meaningful assistant/tool messages from a single-line JSON scroll dump.

2. **Group by rule ID** — if fresh retrieval is needed, pull alerts from Gmail (read-only via `gmail search 'from:italert@nomma.net newer_than:2d'` — see the Work Gmail section in the orchestrator-dispatch skill for the exact script invocation) or from the Wazuh dashboard. Sort into groups by rule ID and level, counting how many per group.

3. **Per-group structured analysis** — for each rule group:
   - **What fired** — rule ID, level, description, agent hostname/category
   - **Why it triggered** — the actual log field or event that matched the rule (path, ETW provider, event ID, script name, source IP). Concrete fields, not security jargon.
   - **Verdict** — false positive (with reference to the suppression rule or reference file), real signal (name the category: spray, brute-force attempt, persistence, alert-checking), or needs verification (with the exact on-host command or Action1-compatible script to run).

   **Verification delivery pattern:** When the verdict is "needs verification," the user prefers to run the check via **Action1** (their RMM tool) rather than PSRemoting/SSH to the endpoint. Provide an Action1-compatible script (no CmdletBinding, no param block, $args for input, [Console]::Out.WriteLine for logging, pipe-delimited output) as the primary method before giving direct PowerShell commands. The script `scripts/file-forensics-action1.ps1` covers the most common case: getting a file's SHA256 hash and Authenticode signature from a remote endpoint. Reference it when verification calls for checking a suspicious binary. If the path differs from the script's default, tell the user to paste it into Action1's Parameters field.

   **Webshell candidate verification:** For PHP files in the webroot with suspicious content (`eval`, `system`, `exec`, base64), follow the workflow in `references/webshell-investigation.md` — content analysis, ownership check (root vs www-data), shell-history cross-reference, and timestamp correlation against known testing activity.

4. **Coverage check** — after analysis, confirm every alert in the window was addressed. List the group counts and note any categories that have no rule explanation yet.
   - **Evidence** — cite the accepted finding from prior work when carrying forward a conclusion.

## Workflow

### 1. Identify the Module Type

| Module | `<wodle name>` | Auth Method | Log Type |
|--------|----------------|-------------|----------|
| Azure-logs Graph | `azure-logs` + `<graph>` | App registration (client_id + secret via `auth_path`) | Entra ID audit/sign-in logs |
| Azure-logs Log Analytics | `azure-logs` + `<log_analytics>` | App registration or `auth_path` | Azure resource logs |
| Azure-logs Storage | `azure-logs` + `<storage>` | Storage account key | Blob storage logs |
| Microsoft Graph | `<ms-graph>` | App registration (client_id + tenant_id + secret_value **inline**) | Security alerts, incidents, Intune audit events |
| Office 365 | `<office365>` | App registration (tenant_id + client_id **inline**, secret in credentials file) | Exchange, SharePoint, Teams audit logs |
| AWS S3 (general) | `aws-s3` | IAM role/keys | CloudTrail, Config, GuardDuty, S3 access logs |
| **Cisco Umbrella** | `aws-s3` + `type="cisco_umbrella"` | IAM keys (S3 bucket access) | **DNS logs + Proxy logs** from Umbrella |

**Module disambiguation (common confusion):**

- **`azure-logs` + `<graph>`** — Entra ID *audit/sign-in logs only*. Credentials via `auth_path` file. No Office 365 workload logs.
- **`<ms-graph>`** — Microsoft Graph *security alerts, Incidents, Intune audit*. Credentials inline in `ossec.conf`. Completely separate from `azure-logs`.
- **`<office365>`** — Office 365 *Management Activity API* (Exchange, SharePoint, Teams, DLP). Uses a different API endpoint and different subscription model than the other two.
- **These three can coexist** in the same `ossec.conf` under separate blocks. They do not conflict.

### 2. Configure the Wodle in `ossec.conf`

Located at `/var/ossec/etc/ossec.conf`. Key options to set:

- `disabled`: `no`
- `interval`: Polling frequency (e.g., `5m`)
- `run_on_start`: `yes`
- `timeout`: Max seconds per execution cycle

For `<graph>` (Entra ID), use `<auth_path>` pointing to a credentials file:

```
/var/ossec/wodles/credentials/<name>_credentials
```

Format:
```
application_id = <client_id>
application_key = <secret_value>
```

Permissions:
```bash
chown root:wazuh /var/ossec/wodles/credentials/<name>
chmod 640 /var/ossec/wodles/credentials/<name>
```

### Office 365 Wodle Config

The `<office365>` wodle uses the **Office 365 Management Activity API** — a separate API from Microsoft Graph. It polls for audit log subscriptions (Exchange, SharePoint, Teams, DLP).

**Auth model:** Unlike `azure-logs(graph)` which reads credentials from a file, the Office 365 wodle needs three credentials passed differently: `tenant_id` and `client_id` inline in the XML, and `<auth_path>` pointing to a credentials file for the secret.

```xml
<office365>
  <disabled>no</disabled>
  <interval>10m</interval>
  <run_on_start>yes</run_on_start>
  <timeout>300</timeout>

  <auth_path>/var/ossec/wodles/credentials/office365_credentials</auth_path>
  <tenant_id>your-tenant-guid</tenant_id>
  <client_id>your-app-client-id</client_id>

  <subscription>
    <name>Audit.Exchange</name>
    <content_type>Audit.Exchange</content_type>
  </subscription>
  <subscription>
    <name>Audit.SharePoint</name>
    <content_type>Audit.SharePoint</content_type>
  </subscription>
  <subscription>
    <name>Audit.General</name>
    <content_type>Audit.General</content_type>
  </subscription>
  <subscription>
    <name>DLP.All</name>
    <content_type>DLP.All</content_type>
  </subscription>
</office365>
```

Credentials file format (`/var/ossec/wodles/credentials/office365_credentials`):
```
application_id = <client_id>
application_key = <client_secret>
```

**API Permissions Required (Application type):**
- `ActivityFeed.Read` — read audit activity logs
- `ActivityFeed.ReadDlp` — read DLP activity logs (optional)

Grant admin consent in Azure Portal → App registrations → API permissions.

**Dashboard location:** Office 365 wodle logs appear in the **Office 365** dashboard tab (unlike `azure-logs` graph data which needs Discover). In Discover: `data.office365: *` or `data.office365.subscription: Audit.Exchange`.

**Note:** The `<tenant_id>` and `<client_id>` in `ossec.conf` must match the Azure app registration. These are *separate from* the credentials file — the file only holds the secret.

### Cisco Umbrella (via S3 Bucket)

Wazuh has a **native built-in integration** for Cisco Umbrella via the `aws-s3` wodle with `type="cisco_umbrella"`. No custom scripts or decoders needed — the wodle handles the CSV-format gzip logs automatically.

**How it works:**

```
Cisco Umbrella → S3 bucket (Cisco-managed or self-managed)
                     ↓
       Wazuh aws-s3 wodle (type="cisco_umbrella")
                     ↓
    Wazuh decoders → Alerts → Dashboard (Discover tab)
```

**Prerequisites:**

1. **Enable S3 log export** in Umbrella Dashboard → **Admin** → **Log Management**
   - Choose either a Cisco-managed bucket (simpler — they give you credentials) or your own self-managed AWS S3 bucket
   - For Cisco-managed: Umbrella provides IAM-style access key + secret. **Save immediately** — shown only once.
   - Logs are CSV-format gzip, written every 10 minutes

2. **Configure AWS credentials** on the Wazuh server:
   ```bash
   # /root/.aws/credentials
   [umbrella]
   aws_access_key_id = <S3_IAM_KEY>
   aws_secret_access_key = <S3_IAM_SECRET>
   ```

3. **Add the wodle configuration** to `/var/ossec/etc/ossec.conf`:
   ```xml
   <wodle name="aws-s3">
     <disabled>no</disabled>
     <interval>10m</interval>
     <run_on_start>yes</run_on_start>
     <skip_on_error>yes</skip_on_error>

     <bucket type="cisco_umbrella">
       <name><S3_BUCKET_NAME></name>
       <path>dnslogs</path>
       <aws_profile>umbrella</aws_profile>
     </bucket>

     <bucket type="cisco_umbrella">
       <name><S3_BUCKET_NAME></name>
       <path>proxylogs</path>
       <aws_profile>umbrella</aws_profile>
     </bucket>
   </wodle>
   ```

4. **Restart** `systemctl restart wazuh-manager`

**Log types consumed:**

| Log Type | `path` value | Content |
|----------|-------------|---------|
| DNS Logs | `dnslogs` | All DNS queries, blocks, allows — includes internal + external, per-device tags like `it-dept` |
| Proxy Logs | `proxylogs` | HTTP/HTTPS proxy traffic (only if Umbrella proxy layer is used) |

**Available but NOT covered by the built-in wodle** (need additional S3 paths + custom decoders): IP logs, Firewall logs, Admin Audit logs.

**Dashboard location:** These logs appear in the Wazuh **Discover** tab under the `wazuh-alerts-*` index. There is no dedicated Cisco Umbrella dashboard panel. Query by:
- `data.integration: cisco_umbrella`
- Or `data.aws.source: cisco_umbrella`

**Custom rules:** The default ruleset is basic. For useful alerting (e.g., "IT device hit a malware block" → critical), add rules to `local_rules.xml`. See `references/cisco-umbrella-s3-setup.md` for ready-made custom rules and decoder notes.

**Caveats:**
- ~10-minute latency — S3 batches are written every 10 minutes
- Credential rotation: both Cisco-managed and self-managed bucket keys can be rotated in the Umbrella dashboard
- The same wodle can coexist with other `aws-s3` bucket entries (for general CloudTrail, etc.) — just add more `<bucket>` blocks
- Adding S3 log export does NOT change Umbrella policies, filtering, or DNS forwarding — staff are unaffected

### Docker Container Monitoring (docker-listener wodle)

The modern approach to container security is the **agent-side `docker-listener` wodle** in the agent's `ossec.conf` (or pushed from the manager via agent group policy — see below). It polls the Docker Engine API socket and forwards container events (start/stop/pause/unpause/create/remove/die, image pull, network changes, health) to the manager. Configure it on **each Docker host's agent**, then surface events in the dashboard via the built-in Docker ruleset + optional local rules.

**Two deployment paths:**

| Path | Where config lives | When to use |
|------|-------------------|-------------|
| **Agent-side** (direct) | Agent's `/var/ossec/etc/ossec.conf` | Standalone hosts, or when you want to control config per-host independently |
| **Manager push** (group policy) | Manager's agent group config (e.g. `linux server` group's `agent.conf`) | Fleet management — manager pushes the wodle block to all agents in the group via central config. **No agent-side ossec.conf edits needed.** The agent pulls the config on next enrollment/connection. |

For the **manager push** path: configure the `<wodle name="docker-listener">` block inside an `<agent_config os="Linux">` wrapper in the group's `agent.conf` at `/var/ossec/etc/shared/<group-name>/agent.conf`:

```xml
<agent_config os="Linux">
    <wodle name="docker-listener">
      <disabled>no</disabled>
      <interval>1m</interval>
      <attempts>5</attempts>
      <run_on_start>yes</run_on_start>
   </wodle>
</agent_config>
```

**⚠️ CRITICAL: No such tag errors for docker_url / remove_containers / pull_on_start.** The Wazuh 4.14 docker-listener C config parser (`wmodules-docker.c`) ONLY accepts these child elements: `disabled`, `run_on_start`, `attempts`, and scheduling tags (`interval`, `day`, `wday`, `time`). Tags like `<docker_url>`, `<remove_containers>`, and `<pull_on_start>` are NOT valid — they produce `"No such tag"` errors and the wodle fails to load. The Docker socket path is configured via the `DOCKER_HOST` environment variable (defaults to `unix:///var/run/docker.sock`). The wodle forwards ALL Docker events; there is no event-type filter.

Ensure connectivity from each agent to the manager on TCP 1514 (events) and 1515 (enrollment/config pull) — without this, the agent can't receive the group config. Then add `wazuh` to the `docker` group for socket access and restart the agent (`systemctl restart wazuh-agent`). After restart, verify the agent pulled the group config: `grep -i "group\|agent.conf" /var/ossec/logs/ossec.log | tail -5` should show a config update.

**⚠️ Defaults trap:** If the group config just has `<disabled>no</disabled>` with no other children, `run_on_start` is **NOT** set (in v4.14.5 source `wm_docker_read` callocs the flags struct and only sets `enabled`; `run_on_start` is never defaulted to 1). So the wodle won't activate until the next interval tick — first events can be delayed. `interval` DOES default to `1m` (`WM_DOCKER_DEF_INTERVAL = 60`, matches docs "Default value 1m") — it is NOT 10 minutes for this wodle (10m is the default for other wodles like `command`/`azure-logs`, not `docker-listener`).

Always explicitly set `run_on_start=yes` and `interval=1m` so `systemctl restart wazuh-agent` starts the listener immediately and events flow without the startup delay.

**Alerts location:** Docker events arrive as alerts on the **manager** (`/var/ossec/logs/alerts/alerts.json`), NOT on the agent. Checking `/var/ossec/logs/alerts/alerts.json` on the agent will fail with "No such file" — that's expected. Always verify from the manager or the Wazuh dashboard (Discover → `rule.groups: docker`).

**✅ VERIFIED END-TO-END on live NOMMA manager (2026-08-17, Wazuh 4.14.x, agent 4.14.5-1 on NOMMA-DOCKER 10.1.0.112):** the full pipeline below was confirmed working — agent 008 → docker-listener wodle → built-in JSON decoder → rule 87907 → `groups:["docker"]` → alerts.json on manager, `location: Wazuh-Docker`. This is the reference proof shape to expect:
```
"rule":{"level":3,"description":"Docker: Command launched in container <NAME>. Action: \"exec_start: ...\"","id":"87907","groups":["docker"]},"agent":{"id":"008","name":"NOMMA-DOCKER","ip":"10.1.0.112"},"data":{"integration":"docker","docker":{"Type":"container","Action":"exec_start: ..."}},"location":"Wazuh-Docker"
```
**Deployment gotchas confirmed in the live run:** (a) group config dir (`agent.conf` + `merged.mg`) was already present dated Aug 14 with identical mtimes — when `merged.mg` is NOT stale, no `agent_groups -s` regeneration is needed (and `agent_groups -s` alone errors "Missing agent ID" — it needs an ID or is unnecessary); (b) `agent_control -l | grep "$(hostname)"` on the MANAGER matches the manager's own local entry (ID 000) — not the agent; use `agent_control -l | grep NOMMA-DOCKER`; (c) the wodle forwards ALL Docker events including noisy `exec_start` healthchecks — filter lifecycle events via dashboard query `rule.groups: docker AND data.docker.Action: (start OR die OR create OR destroy OR pull)`, no custom rule needed.

See `references/docker-container-monitoring.md` for the full group-push workflow and remote-execution one-liner pattern.

**Prerequisites / decision gate first:**

1. Confirm whether a Wazuh agent is already installed on the host (`dpkg -l | grep wazuh`, `rpm -qa | grep wazuh`, `/var/ossec`, `/var/lib/wazuh-agent`, `systemctl status wazuh-agent`). If present and connected → config-only. If absent → install the Wazuh 4.x agent and enroll (agent-auth, ports 1514/1515).
2. **Docker Engine API socket access is the classic failure.** The `docker-listener` wodle runs as the `wazuh` user and must reach `/var/run/docker.sock`:
   - Check `ls -l /var/run/docker.sock`.
   - If socket is `root:docker` 660 → add `wazuh` to the `docker` group.
   - If socket is `root:root` 660 → group membership or socket perms required.
   - Check `echo $DOCKER_HOST` (unset → defaults to `/var/run/docker.sock`).
   - **Security note:** granting the agent the `docker` group is effectively **root-equivalent** on the host (can create privileged containers / read secrets). Get owner sign-off before applying on a production/work host.
3. Docker telemetry is **forward-looking only** — the wodle captures events from when it starts; no historical backfill.

**Exact `docker-listener` wodle block** (merge into agent `<ossec_config>` in `/var/ossec/etc/ossec.conf`):

```xml
<wodle name="docker-listener">
  <disabled>no</disabled>
  <interval>1m</interval>
  <attempts>5</attempts>
  <run_on_start>yes</run_on_start>
</wodle>
```

Then `xmllint --noout /var/ossec/etc/ossec.conf` to validate and `systemctl restart wazuh-agent`. (`docker-listener` accepts `<disabled>` normally; unlike `<ms-graph>`/`<office365>`/`<sca>`.)

**Decoders/rules:** Wazuh ships a **built-in** Docker integration — the bundled decoder already parses docker-listener JSON into the `docker` group. No custom decoder needed for basic container events. For useful alerting, add local rules to `/var/ossec/etc/rules/local_rules.xml` in **103000-103099** (see rule-ID allocation table):
- Base classifier (level 3, group `docker,`) matching `decoded.as: docker`.
- New container created/started (level 5-7), container paused/stopped/removed (level 5), privileged/root-action container (level 10+, MITRE T1610/T1078), suspicious image pull (level 7+).
- Optional frequency rule (N container events in M min → churn/brute-force detection).

**Verification (manager side, after agent restart):**
```sh
# agent connected
/var/ossec/bin/agent_control -l | grep <agent-name>
# docker events arriving
grep "docker" /var/ossec/logs/alerts/alerts.json | tail -20
grep -i "docker-listener" /var/ossec/logs/ossec.log | tail
# dashboard: Discover  rule.groups: docker  (or data.docker: *)
```

See `references/docker-container-monitoring.md` for a worked discovery-scoping checklist and the approved Phase-2 deployment sequence.

### FIM / Syscheck: Hash-Based Malware Detection

**⚠️ Decisive rule-authoring lesson: the `<field name>` for FIM path matching is build-dependent.** The alert JSON `"syscheck":{"path":"/file"}` does NOT tell you whether the match attribute is `file` or `syscheck.path`. The key name in the JSON is NOT the attribute name. Add two diag rules (see troubleshooting ladder step 4 below) to bisect — it takes one restart cycle instead of hours of guessing.

Wazuh's <mark style="background:#ffd43b;color:#000">File Integrity Monitoring (syscheck)</mark> detects malware by computing file hashes (MD5, SHA1, SHA256) and alerting when they change. This catches rootkits replacing system binaries, DLL hijacking, ransomware bulk-modifying files, and backdoor installation — patterns that signature-based AV misses.

**When to use hash-based FIM vs. VirusTotal integration:**
| Approach | Requires | Catches |
|----------|----------|---------|
| <mark style="background:#ffd43b;color:#000">Hash-change detection (no API key)</mark> | Nothing extra | Any unauthorized file modification — self-sufficient |
| VirusTotal hash lookup | VirusTotal API key | Known-malware hashes — limited to VT's database |

For most deployments, <mark style="background:#ffd43b;color:#000">hash-change detection is the right default</mark>. VirusTotal adds value for enrichment but is not a replacement.

**Key syscheck configuration patterns** (merge into `<ossec_config>` in `ossec.conf`):

```xml
<syscheck>
  <disabled>no</disabled>
  <frequency>7200</frequency>               <!-- 2-hour scan -->
  <scan_time>02:00</scan_time>
  <check_sha256sum>yes</check_sha256sum>     <!-- Primary hash -->
  <check_sha1sum>yes</check_sha1sum>
  <check_md5sum>yes</check_md5sum>
  <report_changes>yes</report_changes>        <!-- Diff capture -->
  <disk_quota>100</disk_quota>
  <file_size>1</file_size>
  <max_files_per_second>50</max_files_per_second>
  <file_limit>50000</file_limit>
  <!-- Skip virtual filesystems -->
  <skip_nfs>yes</skip_nfs>
  <skip_dev>yes</skip_dev>
  <skip_proc>yes</skip_proc>
  <skip_sys>yes</skip_sys>

  <!-- Linux: critical binaries + libraries -->
  <directories check_all="yes" recursion_level="1">/bin</directories>
  <directories check_all="yes" recursion_level="1">/usr/bin</directories>
  <directories check_all="yes" recursion_level="1">/sbin</directories>
  <directories check_all="yes" recursion_level="1">/usr/sbin</directories>
  <directories check_all="yes" recursion_level="1">/lib</directories>
  <directories check_all="yes" recursion_level="1">/lib64</directories>
  <directories check_all="yes" recursion_level="1">/usr/lib</directories>

  <!-- Linux: config (use realtime for low-churn high-value paths) -->
  <directories check_all="yes" realtime="yes" recursion_level="1">/etc</directories>

  <!-- Wazuh itself (realtime — detect tampering immediately) -->
  <directories check_all="yes" realtime="yes" recursion_level="2">/var/ossec/bin</directories>
  <directories check_all="yes" realtime="yes" recursion_level="2">/var/ossec/etc</directories>

  <!-- Windows: critical paths (realtime for startup/tasks) -->
  <directories check_all="yes" realtime="yes">C:\ProgramData\Microsoft\Windows\Start Menu\Programs\Startup</directories>
  <directories check_all="yes" realtime="yes">C:\Windows\System32\Tasks</directories>
  <directories check_all="yes" realtime="yes">C:\Windows\System32\drivers\etc</directories>
  <directories check_all="yes" realtime="yes">C:\Program Files (x86)\ossec-agent</directories>

  <!-- Windows: system dirs (scheduled scan) -->
  <directories check_all="yes" recursion_level="1">C:\Windows\System32\drivers</directories>
  <directories check_all="yes" recursion_level="1">C:\Windows\System32</directories>
  <directories check_all="yes" recursion_level="1">C:\Windows\SysWOW64</directories>

  <!-- Exclusions to reduce noise -->
  <ignore>/var/lib/dpkg</ignore>
  <ignore>/var/lib/rpm</ignore>
  <ignore>/var/cache/apt</ignore>
  <ignore>/var/log</ignore>
  <ignore>/var/lib/docker</ignore>
  <ignore>/var/ossec/queue</ignore>
  <ignore>/var/ossec/logs</ignore>
  <ignore>C:\Windows\Prefetch</ignore>
  <ignore>C:\Windows\SoftwareDistribution\Download</ignore>
  <ignore>C:\Windows\WinSxS</ignore>
</syscheck>
```

**WhoDar wildcard gotcha — `whodata`/`realtime` do NOT expand `*`/`?` wildcards.** Wildcard directory globs (`/home/*/.ssh`, `C:\Users\*\Downloads`) are only expanded during **scheduled scans**; the docs note the monitored path "must exist before restarting the Wazuh agent. If not, the module ignores the directory." Putting `whodata="yes"` (or `realtime="yes"`) on a wildcard directory is therefore **silently ineffective** — no who-data events fire. To monitor changing users' `.ssh` in who-data: enumerate the concrete paths actually on the host (e.g. `/home/liam/.ssh`), or keep the wildcard but as a scheduled-scan entry only (`<directories check_all="yes">/home/*/.ssh</directories>`).

**Security note on FIMing `.ssh`:** monitoring `.ssh` for additions/changes is security-positive (detects key backdoors/persistence), but **NEVER add `report_changes` to `.ssh`/key paths** — that diff-capture would ship private-key *contents* through alerts. Keep check-hash-only. Also note `<whodata><provider>audit</provider></whodata>` is valid but redundant: `provider` default is already `audit` (allowed: `audit`/`ebpf`), and audit-provider whodata requires the **auditd service running** on the host or it silently won't fire.

**User-profile monitoring (K-12 student accounts):** `references/user-profile-fim-monitoring.md` — FIM realtime on student-writable `AppData`/`Downloads` paths with concrete (non-wildcard) directory entries + scheduled wildcard scan + PCRE2 path rule scoped by username prefix and executable extension. Covers the realtime-wildcard coexistence gotcha and Entra-email correlation notes.

**Recommended FIM rule ID allocation:** 102000-102099. The standard rule structure:

| Rule ID | Level | Purpose | MITRE |
|---------|-------|---------|-------|
| 102000 | 0 | Parent: syscheck integrity event (w/ built-in 550) | — |
| 102001 | 0 | Parent: syscheck alt events (553,554,596,597,598,716,717) | — |
| 102005 | 5 | File added to monitored directory | T1070.004 |
| 102010 | 7 | File deleted from monitored directory | T1070.004 |
| 102015 | 8 | File modified (metadata or content) | — |
| 102020 | 10 | <mark style="background:#ffd43b;color:#000">Hash changed</mark> (MD5/SHA1/SHA256 mismatch) | T1195, T1554 |
| 102025 | <mark style="background:#ff6b6b;color:#000">15</mark> | <mark style="background:#ff6b6b;color:#000">System binary replaced</mark> — hash change in system dirs | T1195, T1554 |
| 102030 | 12 | Critical config file changed (/etc/shadow, sudoers, sshd_config) | T1070.006 |
| 102035 | 10 | Startup/autorun path changed (Windows) | T1547.001 |
| 102040 | 12 | <mark style="background:#ffd43b;color:#000">Wazuh agent binary/config changed</mark> | T1562.001 |
| 102045 | 10 | Executable file added to monitored directory | T1204.002 |
| 102050 | 8 | Third-party binary changed in /opt | — |
| 102090 | 3 | Catch-all for uncategorized FIM events | — |

**Agent-side FIM:** For Windows endpoints, the syscheck block is defined in the agent's `ossec.conf` (or pushed via central agent config), not the manager's. Use the same `<syscheck>` element structure. Merge realtime monitoring on startup paths, scheduled scanning on system dirs. Exclude browser caches, Windows Update staging, and Prefetch to reduce noise.

**Validation commands:**
```bash
# Check syscheck events in the alert pipeline
grep "syscheck" /var/ossec/logs/alerts/alerts.json | tail -5

# Verify a specific FIM rule fired
grep "102025\|102020" /var/ossec/logs/alerts/alerts.json | jq '.rule.description'

# Check scan completion
grep "Ending syscheck scan" /var/ossec/logs/ossec.log
```

**Rule pattern for FIM events** (syscheck parent rules reference Wazuh built-in IDs 550/553/554/596/597/598/716/717):

```xml
<rule id="102000" level="0">
  <if_sid>550</if_sid>
  <description>NOMMA FIM: syscheck integrity event (parent)</description>
  <group>nomma_fim_event,</group>
</rule>

<!-- Elevate on hash change in system binary paths -->
<rule id="102025" level="15">
  <if_sid>102020</if_sid>
  <field name="syscheck.path" type="pcre2">(?i)^(C:\\\\(Windows\\\\(System32|SysWOW64|System32\\\\drivers)\\\\|/bin/|/usr/bin/|/sbin/|/lib/))</field>
  <description>CRITICAL: System binary replaced — $(syscheck.path)</description>
</rule>
```

**⚠️ FIM child-rule does not fire (parent 550/554 fires, child is silent) — troubleshooting ladder.**

Check in this exact order:

1. **Agent connection** — test events created while the agent was disconnected are silently lost (no backlog, no replay). Verify the agent log shows "Connected to the server" and lock released before re-testing: `tail -5 /var/ossec/logs/ossec.log`.
2. **Did the parent built-in fire?** — confirm rule 554 (added) or 550 (modified) from the agent in question: `grep '"id":"554"' /var/ossec/logs/alerts/alerts.json | grep <agent-name> | tail -3`. If no parent event, the event never reached the manager — fix is agent-side.
3. **Manager restarted?** — custom rules only load on `systemctl restart wazuh-manager`, not on `wazuh-control reload`. If you edited rules after the last restart, restart the manager.
4. **Field name is build-dependent — use diag-rule bisect, do NOT guess.** The decoded field name for the monitored path varies across Wazuh builds. The alert JSON shows the path under `"syscheck":{"path":"/file"}`, but the `<field name="...">` match attribute is NOT the JSON key name. Add two level-3 diag rules to bisect:

   ```xml
   <rule id="100980" level="3">
     <if_sid>554</if_sid>
     <field name="file">\\.php$</field>
     <description>DIAG: field 'file' matched</description>
   </rule>
   <rule id="100981" level="3">
     <if_sid>554</if_sid>
     <field name="syscheck.path">\\.php$</field>
     <description>DIAG: field 'syscheck.path' matched</description>
   </rule>
   ```
   Restart manager, touch a test file on the agent, wait 60s, grep both IDs. The one that fired IS the working field name for your build. Delete the diags, set all real `<field name>` elements to that name, update `$(...)` description references, restart. One cycle — no guessing, no hours of chasing wrong field names.

   - **Do NOT use wazuh-logtest for FIM** — it cannot simulate syscheck events. FIM events are injected by syscheckd internally and bypass the normal decoder pipeline. Logtest returns "No decoder matched" and Phase 3 is empty — this is expected and proves nothing.
   - If a description contains `$(syscheck.path)` or `$(file)` and renders empty, swap to match the working field name.
   - **CONFIRMED on NOMMA manager, Wazuh 4.14.8 (2026-10-26):** the working field name is `file`, NOT `syscheck.path` — despite the alert JSON showing `"syscheck":{"path":"..."}`. Bisect proved it: rule with `<field name="file">\.php$</field>` fired; `<field name="syscheck.path">` was silent. Default to `file` on this manager's build; re-bisect only after a major Wazuh upgrade.

### SCA Custom Policy Authoring (CIS Benchmarks for Intune-Managed Devices)

Security Configuration Assessment (SCA) audits registry state and command output on agents against a YAML policy. It is the Wazuh-native way to check CIS benchmark compliance without external tools.

**Use SCA when:** auditing whether Intune/GPO-applied policies took effect on Windows endpoints, checking registry values against CIS benchmarks, running lightweight command-based compliance checks (e.g., verifying services, firewall rules, or file permissions).

**Do NOT use SCA for:** proving Intune *assigned* the policy (SCA reads registry — same effective state regardless of how it was set), verifying Intune enrollment status, real-time scanning (SCA default interval is 12h), or running heavy commands that impact agent performance.

#### SCA YAML syntax (Wazuh 4.x)

Each check follows this structure:

```yaml
- id: 30000
  title: "Setting display name"
  rationale: "Why this check matters"
  remediation: "How to fix it"
  compliance:
    - cis: ["18.9.4.1"]          # CIS rule number (Enterprise benchmark numbering)
  condition: all                   # all|any|none
  rules:
    - 'r:HKLM\SOFTWARE\Policies\Microsoft\Windows\DataCollection -> AllowTelemetry -> 0'
```

**Rule patterns:**
- `r:key` — registry key exists
- `r:key -> value` — registry value exists (any data)
- `r:key -> value -> 1` — literal match (REG_DWORD 1, NOT REG_SZ "1")
- `r:key -> value -> r:REGEX` — regex match
- `c:command` — command rule (runs as SYSTEM on Windows)
- `n:^(d+) compare >= 1` — numeric comparison
- `condition: all|any|none` — AND/OR/NOT over sibling rules

**Critical: Wazuh reads the 64-bit registry view by default** (PR #832). Never use `Wow6432Node` paths in SCA rules for Intune-written policies — Intune writes to the 64-bit view. The 32-bit view (`WOW6432Node`) is only for 32-bit application settings, never for MDM policy.

**REG_DWORD vs REG_SZ trap:** `-> 1` matches REG_DWORD `1` (4 bytes: 0x01000000) but does NOT match REG_SZ `"1"` (2-byte string). Intune writes DWORDs for all ADMX-backed policies via Settings Catalog, so literal comparison `-> 1` is correct for those. For string-type CSPs, the rule must match the exact string value.

#### CIS Intune vs. Enterprise benchmark — the critical distinction

CIS publishes two separate Windows 11 benchmarks:
- **CIS Microsoft Windows 11 Enterprise Benchmark** — assumes GPO/AD-domain model. Uses 18.x.x.x numbering. Wazuh ships this built-in as `cis_win11_enterprise.yml`.
- **CIS Microsoft Intune for Windows 11 Benchmark** — assumes MDM/Entra-joined model. Different numbering scheme. No Wazuh SCA policy existed publicly before the pipeline below produced one.

**Many CIS 18.x.x.x settings are GPO-only** — they audit registry values or service states that Intune/Settings Catalog cannot modify. Applying the built-in Enterprise benchmark to Intune-managed devices produces permanent failures for settings Intune cannot set, which is misleading.

**Two strategies:**
1. **Supplement** — keep the built-in `cis_win11_enterprise.yml` but add a targeted supplement covering only the Intune-settable subset that matters to your baseline. Accept that GPO-only checks will fail.
2. **Replace** — disable the built-in (`enabled="no"`) and deploy a custom policy that audits only Intune-addressable settings. No false failures, but you maintain your own policy file.

#### Intune CSP registry path patterns: classic vs. WinningProvider

Intune enforces settings via two registry paths depending on the policy type — and the distinction matters for SCA rule authoring:

| Policy type | Registry path | SCA rule type |
|---|---|---|
| **ADMX-backed** (Settings Catalog Administrative Templates) | `HKLM\SOFTWARE\Policies\Microsoft\Windows\[Category]\[PolicyName]` — **same path as GPO** | Static `r:` registry rule — the value is directly at a fixed path |
| **Policy CSP** (native MDM, e.g. `AboveLock/AllowCortanaAboveLock`) | Two-step: **WinningProvider** then **GUID-resolved Providers** | **Command-based `c:` rule** — the GUID in the path is dynamic per device, so a static registry key match won't work |

**~275 of the 457 Intune Benchmark v4.0.0 checks use ADMX-backed paths** — these can use standard `r:` registry rules. **~59 checks use the WinningProvider pattern** and require command-based rules.

#### The WinningProvider two-step pattern (the Wazuh #33139/#33158 false-negative root cause)

When Intune sets a native Policy CSP value, the on-disk registry has two levels:

1. **WinningProvider resolution** — at `HKLM\SOFTWARE\Microsoft\PolicyManager\current\device\[Area]:[Value]_WinningProvider`, a REG_DWORD or string identifies which provider GUID "won" and set this value.
2. **Actual value** — at `HKLM\SOFTWARE\Microsoft\PolicyManager\Providers\{GUID}\Default\Device\[Area]:[Value]`, where `{GUID}` is the WinningProvider GUID from step 1.

Since the GUID is dynamic per-device, **a static `r:` registry rule cannot check the second path**. The Wazuh stock SCA has false negatives here — it checks the classic GPO path (empty on MDM-only devices) and misses the CSP path entirely.

**Solution: PowerShell command-based rules** that resolve the GUID at scan time:

```yaml
- id: 90001
  title: "Ensure 'Allow Cortana Above Lock' is set to 'Block'"
  condition: all
  rules:
    - 'c:Get-ItemPropertyValue -Path "HKLM:\SOFTWARE\Microsoft\PolicyManager\current\device\AboveLock" -Name AllowCortanaAboveLock_WinningProvider -ErrorAction SilentlyContinue | ForEach-Object { $provPath = "HKLM:\SOFTWARE\Microsoft\PolicyManager\Providers\$_\Default\Device\AboveLock"; if(Test-Path $provPath) { (Get-ItemPropertyValue -Path $provPath -Name AllowCortanaAboveLock -ErrorAction SilentlyContinue) -eq 0 } }'
```

**Pitfall — `-ErrorAction SilentlyContinue` is mandatory.** If Intune has never set a CSP, the WinningProvider key doesn't exist and `Get-ItemPropertyValue` throws. The command must silently return a non-match rather than erroring into the SCA logs.

#### The full research-to-YAML pipeline (established in this session)

To author an Intune-specific SCA YAML from scratch:

1. **Obtain the CIS benchmark PDF.** CIS member-gates current downloads, but older versions are recoverable from public GitHub issues (e.g. fleetdm/fleet#31899 carried v4.0.0 as an attachment). Verify page count matches (1,162 pages for v4.0.0), date, and NIST NCP checklist ID.
2. **Extract to structured mapping.** Machine-extract all recommendations: ID, level (L1/L2/BL), title, audit procedure, registry paths, audit method (classic/WinningProvider/service/Local Security Policy/UI-only), remediation (Settings Catalog path or OMA-URI), and CSP documentation URLs. Save as JSON — 457 records for v4.0.0.
3. **Classify each check's audit path.** Read each CIS audit section to determine which registry path pattern applies. Do NOT assume all Intune settings use PolicyManager paths — ~60% use the classic `h check's audit path.** Read each CIS audit section to determine which registry path pattern applies. Do NOT assume all Intune settings use PolicyManager paths — ~60% use the classic `Policies\Microsoft\Windows\...` path because the policy is ADMX-backed and deployed via Settings Catalog.\n4. **Author SCA YAML:** classic-path checks → `r:` rules; WinningProvider checks → `c:` PowerShell rules; services → `r:` on `Start` value or `c:` sc query; user rights and UI-path-only checks → skip (unverifiable on Intune-only devices), documented in a skipped-checks list.\n5. **Validate:** YAML parse (`python3 -c \"import yaml; yaml.safe_load(open(...))\"`), contiguous check IDs, spot-check 5+ rules against the source JSON.\n6. **Deploy** to Windows agent group via `/var/ossec/etc/shared/<group>/`. Disable the stock built-in if replacing.\n\n**Skipped check categories for Intune-only devices (from the real v4.0.0 mapping):**\n| Category | Count | Reason |\n|---|---|---|\n| User Rights Assignments | 35 | CIS audits via secpol UI only; `secedit /export /areas USER_RIGHTS` from SYSTEM context may work but unverified |\n| UI-path-only (no documented registry echo) | 33 | CIS audit procedure says \"navigate UI\" with no registry key listed |\n| Local Security Policy only | 34 | Settings only settable via `secpol.msc`, no CSP mapping |\n\n#### SCA rule file structure — Intune-specific check IDs\n\nUse a unique ID range **90000+** for Intune-specific SCA checks (distinct from the built-in `26000-26353` range used by `cis_win11_enterprise.yml` and the `30000+` custom-range advice above — pick one for your deployment)."}, {"action": "patch", "name": "wazuh-monitoring", "old_string": "### Reference\n\nFor CIS domain notes (Enterprise vs Intune benchmark distinction, version currency, PDF acquisition, community tools like CISPolicyCreator) see the companion reference in the deep-research-prompt-authoring skill: `references/cis-benchmark-domain-notes.md`.", "new_string": "### References\n\n- `references/cis-benchmark-domain-notes.md` — CIS domain notes (Enterprise vs Intune benchmark distinction, version currency, PDF acquisition, community tools like CISPolicyCreator) in the deep-research-prompt-authoring skill.\n- `cis-intune-w11-v4.0.0-sca-mapping.json` (produced by the orchestrator research pipeline) — 457-record JSON mapping of CIS Microsoft Intune Benchmark for Windows 11 v4.0.0 checks to on-device registry paths, OMA-URI/CSP documentation links, and audit methods, ready for SCA YAML generation."}]

**No public Wazuh SCA policy for the Intune benchmark existed before this session — one was produced here (see the research-to-YAML pipeline below).** The CIS Microsoft Intune Benchmark for Windows 11 v4.0.0 (April 2025) was recovered from a public GitHub issue attachment (fleetdm/fleet#31899); the full research mapping (457 checks mapped to on-device registry paths, PowerShell commands, or skipped) is available as a reusable JSON mapping for Wazuh SCA generation.

#### Registry path verification procedure

Intune Settings Catalog writes to `HKLM\SOFTWARE\Policies\Microsoft\Windows\[Category]\[PolicyName]`. These are the **same registry paths as GPO** — but only a subset of 18.x.x.x settings have corresponding Policy CSP nodes. Before adding an SCA check:

1. Confirm the setting exists in **Microsoft Learn Policy CSP** — search `Policy CSP - [Category]` on learn.microsoft.com. If no CSP node exists for the setting, Intune cannot apply it.
2. Verify the exact registry path in the CSP documentation — each CSP page lists the registry path under "Registry key."
3. Cross-reference the **CIS rule number** (e.g., 18.9.4.1) with the CIS benchmark PDF to confirm the setting also appears there.
4. Set the expected value per CIS guidance, using DWORD literal (`-> 0`) for ADMX-backed policies.

**Common Intune-settable CIS 18.x checks verified against Policy CSP:**
| CIS ref | Setting | Registry path | Expected |
|---|---|---|---|
| 18.9.4.1 | AllowTelemetry = 0 | `...\DataCollection -> AllowTelemetry` | 0 |
| 18.9.4.2 | Disable Enterprise Auth Proxy | `...\DataCollection -> DisableEnterpriseAuthProxy` | 1 |
| 18.9.32.1 | Disable Windows Consumer Features | `...\CloudContent -> DisableWindowsConsumerFeatures` | 1 |
| 18.9.32.2 | Disable Windows Spotlight | `...\CloudContent -> DisableWindowsSpotlightFeatures` | 1 |
| 18.10.12.1 | Disable Consumer Account State Content | `...\CloudContent -> DisableConsumerAccountStateContent` | 1 |
| 18.8.21.2 | OneDrive File Sync NGSC | `...\OneDrive -> DisableFileSyncNGSC` | 1 |
| 18.9.102.1.1 | Turn off Autoplay | `...CurrentVersion\Policies\Explorer -> NoDriveTypeAutoRun` | 255 |
| 18.9.4.4 | Do Not Show Feedback Notifications | `...\DataCollection -> DoNotShowFeedbackNotifications` | 1 |
| 2.3.1.5 | SMB v1 disabled | `HKLM\SYSTEM\...\LanmanServer\Parameters -> SMB1` | 0 |

**Common GPO-only CIS checks Intune CANNOT set** (will always fail on Intune-managed devices):
- Service startup type changes (e.g., Xbox services, Print Spooler, etc.)
- Security Options in Local Security Policy (e.g., password policy, account lockout, UAC behavior)
- Specific registry values in `HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System` (some are GPO-only)
- Any setting depending on `secpol.msc` or `gpedit.msc` that has no Policy CSP mapping

#### Deployment via shared agent group (centralized, recommended)

```bash
# On the Wazuh manager
cp cis_win11_intune_l1_sca.yml /var/ossec/etc/shared/<windows-group>/
chown wazuh:wazuh /var/ossec/etc/shared/<windows-group>/cis_win11_intune_l1_sca.yml
chmod 640 /var/ossec/etc/shared/<windows-group>/cis_win11_intune_l1_sca.yml
```

In the group's `agent.conf` (`/var/ossec/etc/shared/<windows-group>/agent.conf`):
```xml
<agent_config>
  <sca>
    <policies>
      <policy>etc/shared/cis_win11_intune_l1_sca.yml</policy>
    </policies>
  </sca>
</agent_config>
```

To disable the built-in Enterprise policy and use only your custom:
```xml
<agent_config>
  <sca>
    <policies>
      <policy enabled="no">ruleset/sca/cis_win11_enterprise.yml</policy>
      <policy>etc/shared/cis_win11_intune_l1_sca.yml</policy>
    </policies>
  </sca>
</agent_config>
```

The agents pick up the policy from the shared directory within the synchronization interval — it lands in the agent's `/var/ossec/etc/shared/` directory. No agent-side ossec.conf edits needed for group policy.

**Verify on the agent:**
```powershell
Get-Content "$env:PROGRAMFILES\ossec-agent\logs\ossec.log" | Select-String "cis_win11_intune"
```

Expected: `DEBUG: Policy "cis_win11_intune_l1" evaluated in ...`

#### SCA limitations for Intune auditing (must state to the user)

1. **SCA audits effective state, not Intune.** It proves the registry value is correct; it cannot tell whether Intune, GPO, a script, or a user set it.
2. **CIS rule number mismatch.** The Enterprise benchmark numbering (18.9.x.x used in the built-in policy) differs from the Intune benchmark numbering. Custom policy compliance tags must cross-reference with the user's actual benchmark PDF.
3. **No enrollment check.** A device removed from Intune that retains registry values still passes SCA — SCA is not an enrollment check.
4. **Settings Catalog disabled = key deleted.** When Intune disables a policy (Disabled), it deletes the registry key entirely, which causes SCA to report "key missing" (a failure). This is correct behavior — the check failed because the policy is not applied.
5. **Scan interval default = 12 hours.** Changes made after the last scan are invisible until the next scan or agent restart.
6. **Registry value type mismatch.** `-> 1` matches REG_DWORD `1` but not REG_SZ `"1"`. Intune writes DWORDs for ADMX policies, but some CSPs write strings. Cross-reference the expected type.

#### SCA rule file structure reference

Full policy file template:
```yaml
policy:
  id: "cis_win11_intune_l1"
  file: "cis_win11_intune_l1_sca.yml"
  name: "CIS Windows 11 Enterprise L1 - Intune Supplement"
  description: "Intune-settable subset of CIS 18.x.x.x checks for Entra-joined devices"

requirements:
  title: "Windows 11 platform check"
  condition: any
  rules:
    - 'r:HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion -> ProductName -> r:^Windows 10'

checks:
  - id: 30000
    title: "Ensure 'Allow Telemetry' is set to 'Enabled: 0 - Security'"
    rationale: "Telemetry data can include sensitive information..."
    remediation: "Configure via Intune: Settings Catalog -> Data Collection -> Allow Telemetry = 0"
    compliance:
      - cis: ["18.9.4.1"]
    condition: all
    rules:
      - 'r:HKLM\SOFTWARE\Policies\Microsoft\Windows\DataCollection -> AllowTelemetry -> 0'
```

**Check ID allocation:** Use 30000+ for custom Intune-targeted SCA checks. The built-in `cis_win11_enterprise.yml` uses IDs 26000-26353+ — custom IDs in 30000+ avoid collisions and are visually distinct.

#### Reference

For CIS domain notes (Enterprise vs Intune benchmark distinction, version currency, PDF acquisition, community tools like CISPolicyCreator) see the companion reference in the deep-research-prompt-authoring skill: `references/cis-benchmark-domain-notes.md`.

### External Malware-Hash Feeds into CDB Lists

#### Required phased rollout for Windows hash detection

Keep the two goals distinct: **FIM** detects a file creation, deletion, or hash change in a monitored path and is the recommended first pilot; **CDB matching** detects only an observed hash present in an approved known-bad list. A FIM alert is not itself a malware verdict, and a CDB list without a manager-side lookup rule produces no alert.

Before creating a production CDB lookup rule, obtain a representative FIM event from the installed release and test it with `/var/ossec/bin/wazuh-logtest`. Use the decoded field proven there (commonly `sha256`); do not substitute indexed alert field names such as `syscheck.sha256_after`. This is version-sensitive and mandatory before deployment.

Pilot narrow Windows persistence paths plus an approved local writable staging directory. Do not begin by monitoring all of `C:\\Windows`, all profiles, Downloads, or browser caches in realtime. Test positive and negative matching using an organization-created benign file and temporary test CDB entry; do not use real malware, and use EICAR only if security policy explicitly permits it. Keep FIM and detection separate from automated response.

For public malware-hash feeds, treat ingestion as a separate, controlled pipeline rather than downloading directly into `/var/ossec/etc/lists`. The durable pattern is: authenticate to the vendor, fetch to a temporary file, verify the response is the expected feed format, normalize to Wazuh CDB syntax (`unique_hash:` or `unique_hash:metadata`), validate hash lengths/charset and record counts, atomically replace the list, then restart the manager because CDB lists are loaded at analysis-engine startup. Confirm the exact FIM hash field with `wazuh-logtest`; current Wazuh docs expose post-change fields such as `md5_after` and `sha256_after`, while the malware example uses `md5`.

MalwareBazaar is a suitable primary source for known malware file hashes, but current official docs require an abuse.ch Auth-Key for API/export access. Prefer its authenticated CSV/plain-text exports over sample downloads. Respect the documented recent-export interval (not more often than every 5 minutes), full-export interval (not more often than hourly), and the separate 2,000 sample-downloads-per-IP/day limit. Treat ThreatFox as structured supplementary IOC data, not a drop-in CDB hash file; URLhaus is primarily URL/domain intelligence.

**Keyed-vs-keyless triage:** when the user cannot obtain an abuse.ch Auth-Key, do not rewrite the whole plan — decompose it. Feodo Tracker blocklist and URLhaus domain exports are keyless public downloads; only the ThreatFox API (and MalwareBazaar API/export) need the key. Keep the keyless feeds, replace only the keyed one. See `references/keyless-threat-intel-cdb-feeds.md`.

Never claim a feed is current, anonymous, or commercially licensed without checking the live official endpoint and terms. Record source URL, retrieval time, format, feed age, record count, parser version, and license/use classification. Reject authentication pages, error JSON, truncated/empty responses, duplicate keys, malformed hashes, and implausible count changes. Keep an existing last-known-good list if an update fails, and alert on feed staleness.

#### ALWAYS read the target repo's rules before building the ingestion script

The generic Wazuh CDB docs are a starting point, NOT ground truth for a repo that already has rules. The NOMMA repo's deployed design diverges from the generic docs in ways that break a docs-driven script: CDB grammar `hash:family:source:date` (not bare `hash:`), NOMMA's 0913 rule matches all of `syscheck.md5_after`/`.sha1_after`/`.sha256_after` (not just SHA-256), and the list is rebuilt via `ossec-makelists`. A script built only from the generic docs produces a list the deployed rule can never match. Before delegating/building: (1) `grep '<list"'` the repo's rules + `<ruleset>` in manager config to get the exact CDB path and fields matched; (2) read the `.cdb` file header for its line grammar; (3) read any IOC-feed-health decoder (e.g. `nomma-ioc-update`) so the script's audit line satisfies its field regex; (4) rule comments often already NAME the missing script (e.g. `update-malware-iocs.sh`) — that is the designated artifact name to use.

#### The feed's real schema, and VERIFY AGAINST A LIVE CAPTURE (not invented fixtures)

The live MalwareBazaar export is **quoted-CSV** (see references for the exact shape), NOT a bare comma-separated file. The critical workflow lesson: a parser can pass every synthetic fixture and still reject the real feed, because fixtures are easy to author against a schema that doesn't exist. Before shipping/accepting any feed-ingestion script: capture a small real export once (authenticated, HTTP 200), commit it as `live-ground-truth.csv`, and prove the script parses THAT — a fixtures-only green run is not evidence the pipeline works end-to-end. Synthetic fixtures are for edge cases (bad-login.html, error-JSON, empty, dedup, malformed hash), not as the primary correctness proof.

See `references/public-hash-feed-cdb-research.md` for the authoritative URLs, exact Wazuh examples, feed refresh/rate/licensing notes, and unresolved version/field checks.

For a concrete, fixture-tested implementation of this pipeline see
`references/update-malware-iocs-cdb-pipeline.md` — the exact `hash:family:source:date`
grammar, the `NOMMA_IOC_UPDATE|...` decoder line contract, the validated
dry-run-default → atomic-replace-with-last-good build flow, must-match awk CSV
pitfalls, and a reusable fixture/validation strategy.

### 3. Validate Config

```bash
# Install XML validator if missing (Debian package name differs from binary)
apt install libxml2-utils -y
xmllint --noout /var/ossec/etc/ossec.conf

# Test rules syntax
/var/ossec/bin/wazuh-logtest
```

### 4. Troubleshoot Module Errors

```bash
# Check module lifecycle
grep "azure-logs\|ms-graph\|office365\|aws-s3" /var/ossec/logs/ossec.log | tail -30

# Test credentials directly (Azure example)
curl -s -X POST \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "client_id=$(awk '/application_id/{print $3}' /path/to/credentials)" \
  -d "scope=https://graph.microsoft.com/.default" \
  -d "client_secret=$(awk '/application_key/{print $3}' /path/to/credentials)" \
  -d "grant_type=client_credentials" \
  "https://login.microsoftonline.com/<tenant>/oauth2/v2.0/token"
```

### 5. Add Custom Rules

Append to `/var/ossec/etc/rules/local_rules.xml` — the ONLY rule file Wazuh loads automatically.

**Separate custom rule files (e.g. `nomma-linux.xml`, `nomma-windows.xml`):** every other file in `/var/ossec/etc/rules/` silently load nothing unless it is named in the `<ruleset>` section of `/var/ossec/etc/ossec.conf`, one `<rule>` element per file. The section in Wazuh 4.x is `<ruleset>`, NOT `<rules>`:

```xml
<ruleset>
  <!-- ...decoder_dir / rule_dir / rule_exclude / lists... -->
  <rule>etc/rules/nomma-linux.xml</rule>
  <rule>etc/rules/nomma-windows.xml</rule>
</ruleset>
```

- **The per-file element is `<rule>`, NEVER `<include>`.** `<include>` is an OSSEC 2.x tag; on Wazuh 4.x analysisd dies at startup with `ERROR: (1230): Invalid element in the configuration: 'include'.` → manager down until fixed.
- **`<rule>` paths are relative to `/var/ossec`** — the `etc/rules/` prefix is required. A bare `<rule>nomma-linux.xml</rule>` resolves to `/var/ossec/nomma-linux.xml`, which does not exist, so the rules do not load.
- **A file sitting in `/var/ossec/etc/rules/` WITHOUT an ossec.conf line is not loaded** (only `local_rules.xml` is). Before assuming a custom rule file is live, confirm the include line exists: `grep -n 'nomma\|cadet_install' /var/ossec/etc/ossec.conf`.
- **Fix-by-sed must match the ACTUAL on-disk line.** Grep the current line first (`grep -n 'nomma' /var/ossec/etc/ossec.conf`); a sed pattern written against the intended target (e.g. one that assumes an `etc/rules/` prefix) silently matches nothing when the file contains a bare filename — the grep output stays unchanged and the misconfig persists. After any sed, grep again: no change = no match.
- Full deploy-and-verify recipe (ruletest file, expected rule-ID table, duplicate-ID gate): `references/rule-tuning-and-fp-workflow.md`.

**Rule ID allocation:** Choose a range above the built-in IDs:
- Azure rules: 87800-87899
- Office 365 rules: 87000-87099
- ms-graph rules: 99500-99699
- **Custom event rules: 101000-101099** (cloud, process, network detections)
- **Windows detection rules: 101200-101299** (process creation, MSI install, Sysmon — user-gated install/download detection)
- **FIM/syscheck rules: 102000-102099** (hash-based file integrity monitoring)
- **Docker container rules: 103000-103099** (docker-listener wodle container activity)
- **Email/alerting rules: 104000-104099** (email notifications, test/throwaway rules, alert routing — NOMMA uses 104000 for the email pilot)
- **Correlation rules: 110000-110199** (cross-source)

Pattern for tag-based rules:

```xml
<group name="entra_id,authentication,">

  <!-- Base classifier (level 3, quiet) -->
  <rule id="101000" level="3">
    <decoded_as>json</decoded_as>
    <field name="azure_aad_tag">entra-signins</field>
    <description>Base: sign-in event</description>
    <options>no_full_log</options>
  </rule>

  <!-- Detection (higher level, with field match) -->
  <rule id="101010" level="10">
    <if_sid>101000</if_sid>
    <field name="status.errorCode" type="pcre2">50074|50076|50079|50097</field>
    <description>Alert: MFA failure — $(status.failureReason)</description>
    <group>mfa_failure,</group>
  </rule>

  <!-- Frequency threshold (5+ in 10 min) -->
  <rule id="101004" level="8" frequency="5" timeframe="600">
    <if_matched_sid>101003</if_matched_sid>
    <description>Alert: 5+ events in 10 min</description>
  </rule>

</group>
```

### 6. Locate Logs in Dashboard

No dedicated module panel exists for `azure-logs` wodle logs (the "Office 365" dashboard tab is for the separate `office365` wodle). Use **Discover** tab:

- Query: `data.azure_aad_tag: <your-tag>`
- Or Security Events filter: `rule.groups: <your-group>`
- Or raw OpenSearch: `wazuh-alerts-*` index

### Dashboard GUI: Safely Add and Test a Local Rule

For Wazuh 4.x Dashboard, use **Server management > Rules** to manage local custom rules and **Tools > Ruleset test** as the GUI equivalent of `wazuh-logtest`.

1. Open `/var/ossec/etc/rules/local_rules.xml` in **Server management > Rules**. Never edit `/var/ossec/ruleset/rules/`; upgrades can overwrite it.
2. Before editing, copy the entire displayed file as a rollback record. Dashboard editors can re-render or alter XML content after save.
3. Append a new custom rule as a sibling inside the existing local `<group>` block, immediately before its closing `</group>`. Do not replace the whole file, add a second XML declaration, or paste a rule outside every group.
4. Save, then re-open/reload the editor and verify all original content remains and the new rule is present exactly once.
5. In **Tools > Ruleset test**, test with the actual raw event, not the alert JSON. Confirm the expected final rule ID and level; then run a near-match negative test to prove unrelated events remain alertable.
6. Saving permits Ruleset Test, but live alerts use the new rule only after the Wazuh manager reloads/restarts. Use the Dashboard apply/restart action if exposed, then check **Server management > Status** and **Server management > Logs** for a healthy manager and no XML/ruleset-load errors.

**Rootcheck false-positive example:** Create a level-0 child of built-in rule `510`, scope it to `^rootcheck$`, and match only the exact approved finding. For a Windows literal path in a PCRE2 `<match>`, use doubled backslashes; XML negative lookbehinds must retain `&lt;`, rather than a literal `<`. A manager-local rule cannot generally restrict this static Rootcheck location to one agent, so disclose when an exception is manager-wide.

### 5a. Test Custom Rules with Real Events

Archives rotate into dated subdirs — `archives.log` only holds today's pre-rotation events.
Past events (e.g., an Sep-24 alert) are in:

```bash
zgrep -m1 'MsiInstaller' /var/ossec/logs/archives/2026/Sep/24/ossec-archive-24.log.gz
```

Always use the **raw archive line**, not synthetic JSON, in `wazuh-logtest`:

```bash
/var/ossec/bin/wazuh-logtest
# paste the raw archive line — decoder will be `windows_eventchannel`
```

**When `<logall>no</logall>` — archive files don't exist.** The zgrep returns nothing.
Reconstruct the raw event from a decoded alert in alerts.json instead:

1. `grep -m1 '<rule-id>' /var/ossec/logs/alerts/alerts.json`
2. Copy the `"data":{...}` block — those are the wodle's decoded fields.
3. Wrap them as top-level fields (strip the `"data":` nesting), add root fields (`id`, `createdDateTime`, `azure_tag`, etc.) from the same alert.
4. Paste into wazuh-logtest. The json decoder handles this because the reconstructed event shares the same field shape as the raw wodle output.

This works only for JSON-decoded logs (azure-logs, ms-graph, office365, aws-s3).
For windows_eventchannel rules the real archive line is irreplaceable — trigger
the event on an endpoint and grep alerts.json for `"location":"<channel>"`
to pull the raw log field.

**Diagnose full_log availability first:** alerts.json entries may not carry `full_log`
depending on config. Check with:
```bash
python3 -c "import json; print(sorted(json.load(open('/var/ossec/logs/alerts/alerts.json')).keys()))"
```
If `'full_log'` is absent, the raw event line is not stored in alerts. When archives
are also disabled (`<logall>no</logall>`), the raw event is irrecoverable from the
manager. In this case the eventchannel decoder cannot be exercised in logtest —
see "Wazuh-logtest decoder mismatch" below for the production-only fallback.

Real trigger on the endpoint:

```powershell
msiexec /i <any>.msi /qn
```

Check: `tail -f /var/ossec/logs/alerts/alerts.json | grep -E '<rule-ids>'`

### 6. Restart Manager

```bash
systemctl restart wazuh-manager
```

If the dashboard API returns 500 on restart request:
- The config was likely saved but API validation timed out
- Restart via CLI bypasses the API entirely
- Check `/var/ossec/logs/api.log` for `Timeout executing API request`

If the dashboard returns 500 on **role mapping create** (SSO setup), the API actually returned 400 — see **Role mapping 500/400 trap** under General pitfalls and `references/sso-rolemapping-debug.md`.

## Upgrade & Password Management

Full recipe in `references/upgrade-and-password-management.md`. Always-on rules:

- **Upgrade order is fixed: indexer → server (manager) → dashboard → agents.** All central components must run the identical version including patch level; manager must be same-or-newer than agents. No downgrade below the Lucene boundary (4.12+) without a fresh indexer.
- **The passwords tool writes local files BEFORE the live indexer accepts them.** `wazuh-passwords-tool.sh -u admin -p ...` updates `/etc/wazuh-indexer/opensearch-security/internal_users.yml` and Filebeat config, then pushes via securityadmin. If that load fails (`ERROR: Could not load the changes`), the running indexer still has the OLD password in memory — and Filebeat/Dashboard may already hold the NEW one, so auth can break on both. Do NOT re-run blindly; apply the already-written yml with `/usr/share/wazuh-indexer/bin/indexer-security-init.sh`, then sync keystores.
- **After changing the indexer `admin` user, sync two keystores or the manager loses indexer connectivity:** `echo '<pass>' | filebeat keystore add password --stdin --force` AND `echo '<pass>' | /var/ossec/bin/wazuh-keystore -f indexer -k password`, then restart `filebeat` + `wazuh-manager`. Verify with `filebeat test output` (expect `talk to server... OK`) and `curl -k -u admin:'<pass>' https://localhost:9200`.
- **`wazuh-manager` default systemd `TimeoutSec=45` kills slow starts** (indexer still warming, big ruleset); the package install looks hung and the dashboard shows "No API available". Fix: `systemctl edit wazuh-manager` → `TimeoutStartSec=300 TimeoutStopSec=300`, daemon-reload, restart, then `dpkg --configure -a`.
- **Never append the Wazuh apt repo line twice.** Write `/etc/apt/sources.list.d/wazuh.list` with `>` (overwrite), not `tee -a`, or apt floods "configured multiple times" warnings. After an upgrade, pin the repo (`sed -i "s/^deb /#deb /" ...`) so apt doesn't pull Wazuh mid-cycle.

## Dashboard Service Diagnostics

Diagnose the "Wazuh dashboard server is not ready yet" response or ERR_CONNECTION_REFUSED. These are **two different symptoms with different root causes**:

| Symptom | Meaning | Root cause likely |
|---|---|---|
| ERR_CONNECTION_REFUSED (browser shows Chrome net error) | TCP connect rejected — nothing listening on 443 | Dashboard process down, port not published, firewall RST |
| "Wazuh dashboard server is not ready yet" (dashboard page itself) | Dashboard process running but cannot reach the indexer | Indexer not ready, auth mismatch, network/firewall between dashboard and indexer on 9200 |

### Ordered diagnostic workflow (on the Wazuh server)

```bash
# 1. Are the services actually running?
systemctl status wazuh-dashboard wazuh-indexer wazuh-manager

# 2. Is 443 listening? (ERR_CONNECTION_REFUSED → this will be empty)
ss -tlnp | grep -E ':443|:9200'

# 3. If "not ready yet": is the indexer reachable and healthy?
curl -sk -u admin:YOUR_REAL_PASSWORD https://localhost:9200/_cluster/health?pretty

# 4. Dashboard journal — what does IT see when it tries to connect?
sudo journalctl -u wazuh-dashboard --since "30 min ago" --no-pager | grep -iE "error|fail|refused|timeout|not ready" | tail -30

# 5. Indexer journal — did IT fail to start?
sudo journalctl -u wazuh-indexer --since "30 min ago" --no-pager | grep -iE "error|fail|red |exception" | tail -30

# 6. Disk space — indexer goes red when disk fills
df -h /
```

### What the results mean

- **Indexer health `green`** → the issue is dashboard↔indexer connectivity (certs, `opensearch.hosts`, or auth credentials in `/etc/wazuh-dashboard/opensearch_dashboards.yml` not matching the indexer's `internal_users.yml`)
- **Indexer health `red` or curl fails auth/timeout** → the indexer itself is the problem (usually disk space, JVM heap, or stuck initial securityconfig setup)
- **ERR_CONNECTION_REFUSED but `systemctl status wazuh-dashboard` shows active** → the dashboard just restarted and hasn't bound 443 yet — wait 15-30s and retry; if it persists, the dashboard is crash-looping, read the journal

### Pitfalls

- **`sudo` required for full journalctl.** Without `sudo`, `journalctl -u wazuh-dashboard` may show "-- No entries --" when the service has errors. The user needs `sudo usermod -aG systemd-journal <user>` or run with `sudo`.
- **Placeholder password becomes shell redirect.** Running `curl -sk -u admin:<pass> ...` with literal `<pass>` (not a real password) causes bash to interpret it as a file redirect (`-bash: pass: No such file or directory`). The curl never runs. Use the actual admin password, or a variable.
- **"not ready yet" is NOT a dashboard process crash.** The dashboard process is healthy and listening; this message means its backend health-check to `opensearch.hosts` (default localhost:9200) failed. Don't restart the dashboard — check the indexer.
- **Indexer can show `active (running)` in systemd while being unreachable on 9200.** The Java process may be alive but the OpenSearch API hasn't finished bootstrapping, or a cluster health check loop is hung. Read the journal, don't trust `systemctl status` alone.

### Performance degradation (not a hard-down)

The commands above cover service-down states. For **slow login, slow pages, timeouts while the dashboard is up**, see the separate reference: `references/wazuh-performance-diagnostics.md`. The top causes are indexer JVM heap exhaustion, disk watermarks/I/O, and shard/index explosion from unpruned daily indices.

## Forced end-to-end email test (verified pattern, NOMMA 2026-10-09)

To prove alert→email delivery without waiting for a real event: add a temporary `<localfile><log_format>json</log_format><location>/tmp/test.json</location></localfile>` block in its own `<ossec_config>` at the end of ossec.conf, restart manager, then write a real-layout test event into that file. The event traverses the genuine pipeline (logcollector → analysisd → maild → Postfix). Traps learned live:

- **Rewriting the test file with `>` is invisible.** logcollector tracks its read offset; recreate the file (`rm` then `>`) so it reads from scratch, and give each event a fresh unique id. Allow ~15s for pickup.
- **`<options>alert_by_email</options>` on a rule DOES deliver email below the global `email_alert_level`** — verified: rule level 10 emailed while `email_alert_level` was 13. `wazuh-logtest` shows `mail: 'True'` for such rules; trust it.
- **Empty `zgrep` on archives means nothing** when `logall` is `no` — archives are not written at all. Glob shape for real archives: `archives/YYYY/Mon/DD/ossec-archive-DD.log.gz` (day subdirectory).
- Remove the block by truncating exactly the appended lines (`tail -N` to verify, `head -n -7` to cut) — a bare `sed '/nonus-test/d'` leaves a broken XML block and kills the manager on restart.

## Known Pitfalls

### Docker-listener wodle

- **`<docker_url>`, `<remove_containers>`, `<pull_on_start>` are NOT valid XML tags in Wazuh 4.14.** The docker-listener C config parser (`wmodules-docker.c`) only accepts `disabled`, `run_on_start`, `attempts`, and scheduling tags (`interval`, `day`, `wday`, `time`). Using any of the invalid tags causes `"No such tag 'X' at module 'docker-listener'."` and the wodle fails to load entirely. The Docker socket path is read from the `DOCKER_HOST` environment variable (defaults to `unix:///var/run/docker.sock`). The wodle forwards ALL Docker events — there is no event-type filter.
- **`systemctl restart wazuh-agent` required after config push.** The group config is pushed automatically via `merged.mg`, but the wodle process is started at agent boot. A restart is needed to actually start the docker-listener.
- **Stale `merged.mg` — config updated but agent never gets it.** The file that is ACTUALLY shipped to agents is the compiled `merged.mg` in the group dir, NOT the raw `agent.conf`. If you edit `agent.conf` but the manager never rebuilds `merged.mg`, the agent keeps running the old config silently. Diagnose by comparing mtimes: `ls -l /var/ossec/etc/shared/<group>/` — if `agent.conf` is newer than `merged.mg`, the manager has NOT regenerated the compiled file. Fix: force regeneration then restart the agent — `sudo /var/ossec/bin/agent_groups -s && sudo systemctl restart wazuh-manager`, then `sudo systemctl restart wazuh-agent` on the client.
- **Group directory name is case-sensitive and may differ from how the user says it.** A user saying "linux server group" may have a dir `Linux-Servers/`, not `linux-server/`. Never guess the path — locate it: `grep -rl "<wodle name=\"docker-listener\"\|docker-listener" /var/ossec/etc/shared/ 2>/dev/null`. That returns the exact `agent.conf` (and its `merged.mg`) to edit.
- **Confirm the agent is actually assigned to the group.** `agent_control -l | grep <name>` only proves the agent is connected, not which group it enrolled in. Group assignment is separate — verify via the recipe above (the group dir that `grep -rl` returns is the one that will apply to it).

### Azure-logs Graph Module

- **`identityProtection/` endpoints unsupported:** The `azure-logs` wodle's graph module hardcodes an `activityDateTime` filter in the URL query. The `riskyUsers` and `riskDetections` endpoints in MS Graph do not support this filter — they use `riskLastUpdatedDateTime`. Any request with these endpoints will return **Bad Request (400)**.
- **Risk detection still works** via the `riskLevel` field in sign-in log responses (`auditLogs/signIns`). No need for separate riskyUsers/riskDetections queries.
- **No disk files in Wazuh 4.x:** The `azure-logs` wodle sends logs directly to the analysis engine and indexer. The `/var/ossec/logs/azure-logs/` directory does not exist. Don't expect disk files.
- **403 Forbidden on Graph requests** usually means API permissions were granted as **Delegated** instead of **Application** type, or admin consent was never granted. Check in Azure Portal → App registrations → API permissions → look for "Granted for <tenant>".
- **Secret expires:** Azure app registration client secrets have a configurable lifetime (default 6-12 months). Set a calendar reminder to rotate.

### Windows eventchannel rules — user field limitation

- **MsiInstaller EventID 1033/1034/1035 carry NO user field.** These events only log product name, version, language, and an opaque binary GUID — no SubjectUserName or UPN. A rule referencing a user field (e.g. `win.eventdata.subjectUserName`, `win.eventdata.user`) or with a description like "by : " will have an empty capture. User-gated alerting ("only trigger for UPN starting with cadet") cannot work on these events alone. Source from Security 4688 (process creation carries SubjectUserName) or Sysmon (user field present). The standard pattern: parent rule matching 4688 with user regex, child rule for installer process names, level-0 exclusion for SYSTEM/computer-account installs (Intune, Action1, SCCM).

### General

- **`verify-agent-conf -f` is the manager-side syntax gate for centralized agent.conf.** Always stage as `agent.conf.tmp`, run `/var/ossec/bin/verify-agent-conf -f <tmp>`, then `mv` to `agent.conf`. The manager's own parser is the definitive syntax gate — XPATH or-lists, `<query>` filtering, and XML structure are all checked here before any agent touches the config. Use `chown wazuh:wazuh; chmod 660` on the staged file.

- **Eventchannel `<query>` XPATH uses `Event/System[...]` or-list syntax.** Multiple EventIDs: `Event/System[(EventID = 1116) or (EventID = 1117)]` is valid with or without parentheses. Level filter for System/Application: `Event/System[Level &lt;= 3]` is valid. The alternative `<QueryList>` form also works but requires XML entity escaping (`&lt;QueryList&gt;`). Only use the simple form in centralized config.

- **`client_buffer` `<queue_size>` is event count, not bytes.** Range: 1–100000, default 5000. `<events_per_second>` (1–1000, default 500) is optional. Raised buffer prevents Sysmon + 4104 bursts from silently dropping events. Set to 10000–20000 for school fleets with PowerShell-heavy lab periods.

- **`C:\Users\*` wildcards in syscheck directories require agent >= 4.6.** Older agents do not resolve `*` — the directory is silently ignored. Deploy wildcards only on 4.6+ agents; on older agents, use explicit per-profile paths (e.g., `C:\Users\cadet-bob\AppData\Local\Temp`).

- **`windows_registry arch="both"` covers the Wow6432Node (32-bit view) automatically.** No separate Wow6432Node path needed. The default arch is `32bit` — always set `arch="both"` for Run/RunOnce keys to catch both 32-bit and 64-bit install paths.

- **Anti-tampering `<wazuh_config><anti_tampering>` is Linux-only in current Wazuh docs (4.14.x).** The feature was renamed/restricted to `package_uninstallation` and listed only under Linux agent documentation. Do NOT include `<anti_tampering>` in a Windows agent group's centralized config unless you have specifically tested that your agent build accepts it — watch ossec.log for `Invalid element` warnings. Use Defender Tamper Protection (Intune) for Windows agent self-protection instead.

- **Sysmon EIDs 22 (DNS query), 25 (process tampering), 29 (FileBlockExecutable) do not decode with stock Wazuh decoders.** The stock `0380-windows_decoders.xml` only covers EIDs 1–8, 10, 11, 13, 15. EIDs 22/25/29 arrive as raw events with minimal decoded fields. To get full `win.eventdata.*` fields for these EIDs, copy the decoder pattern into a local `decoder_file` — never edit the stock file (overwritten on upgrade). This is manager-side work; agent.conf cannot fix it.

- **Nested `<group>` elements in RULE files are INVALID and crash the manager.** Wazuh's analysisd rule parser accepts multiple TOP-LEVEL `<group>` blocks in one file (its lenient parser), but a `<group>` nested inside another `<group>` produces `ERROR: Invalid configuration. 'group' is not a valid element.` → `CRITICAL: (1220): Error loading the rules` → wazuh-manager fails to start, down until fixed. Do NOT wrap a multi-group rule file in a single outer root to satisfy xmllint — that nesting is what breaks Wazuh. Multi-root files fail xmllint with 'Extra content at the end of the document' — that is cosmetic; validate such files with `wazuh-logtest` (reaches the prompt = ruleset parses) instead of xmllint. Fix-by-sed line numbers is fragile after edits shift lines; paste the whole corrected file instead.

- **CDB list updates REQUIRE `systemctl restart wazuh-manager`, NOT `wazuh-control reload`.**
  CDB lists are loaded into analysis-engine memory at startup. `wazuh-control reload`
  reloads rules and decoders only — it does NOT re-read CDB list files from disk. After
  atomically replacing a CDB list, `systemctl restart wazuh-manager` is required for the
  new entries to take effect. Confirmation step: after restart, match a known entry from
  the new list against a test event in wazuh-logtest.

- **There is no `wazuh-control alert` command.** `wazuh-control` accepts only standard
  lifecycle subcommands (start/stop/status/reload/restart/enable/disable/version/info/config).
  To send a test alert at a specific level (e.g. L12 for email verification), create a
  temporary throwaway rule at that level in local_rules.xml, restart the manager, confirm
  the alert fires in alerts.json (and email/notification if configured), then remove the
  test rule and restart again.

- **Rule-ID collision detection: grep-first, don't rely on memory.**
  Before renumbering any rule, `grep -rn 'id="<TARGET_ID>"' /var/ossec/etc/rules/` across
  ALL custom rule files. Wazush resolves duplicates by load order (alphabetical by filename),
  but silent collisions (no duplicate-ID error) can occur when one copy is in local_rules.xml
  and another in a 09xx file. Procedure: (1) grep for every occurrence of the suspected
  duplicate ID, (2) diff the rule bodies to decide which copy is canonical (usually the one
  in the more-specific file, e.g. 0901-nomma-ransomware.xml over local_rules.xml), (3)
  renumber the non-canonical copy into the next free range, (4) xmllint validate both files,
  (5) restart and grep ossec.log for 'duplicate'/'Overwrite' to confirm clean.

- **Eventchannel log collection in `agent.conf` requires the `<localfile>` wrapper.** `<log_format>`/`<location>` are children of `<localfile>`, which goes inside `<agent_config os="Windows">`. Bare pairs under `<agent_config>` fail API save with `Invalid element in the configuration: 'log_format'` (dashboard shows AxiosError; disk config untouched). One `<localfile>` per `<agent_config>`; channel set for install detection: Security, Application, System, Sysmon/Operational (needs Sysmon installed), PowerShell/Operational (needs script-block logging policy), Windows Defender/Operational. Pilot 3-5 machines — Sysmon/PS is chatty.

- **alerts.json rule-ID extraction requires `jq`, not bare grep — two separate traps.**

  **Trap A — key collision:** The `"id"` JSON key appears in both `"rule":{"id":"..."}` and `"agent":{"id":"..."}` objects. `grep -oE '"id":"[0-9]+"'` mixes agent IDs into the rule-ID count. Fix: use `jq -r '.rule.id' /var/ossec/logs/alerts/alerts.json | sort | uniq -c | sort -rn | head -20`.

  **Trap B — substring match in other fields:** Bare `grep 100973` can match numeric substrings in completely unrelated fields — `eventRecordID: "8100973"`, hex exec IDs (`...100976...`), timestamps, or any field containing that digit sequence. Always scope the grep pattern to the exact JSON key: `grep -m1 '"id":"100973"'` or use `jq` to select by rule.id. The same pitfall applies to `zgrep` in archives — numeric strings appear in many places.

- **local_rules.xml "Extra content at the end of the document" = multiple root `<group>` elements.** Wazuh's XML parser tolerates multiple top-level groups in a rule file; strict `xmllint` rejects them with `Extra content at the end of the document`. The typical cause is a pasted-in second `<group>` block after the first group's closing `</group>`. Wazuh still loads the file, but `xmllint`-based CI will fail. Fix: wrap all groups in a single root `<group>`, or inline the second group's rules into the existing one. Run `grep -n '<group\|</group>' /var/ossec/etc/rules/local_rules.xml` to see the structure.

- **`<smtp_server>local</smtp_server>` does NOT mean localhost.** Wazuh treats the value as a hostname — `"local"` doesn't resolve, so `maild` reads alerts and silently sends nowhere (no error, no mail). Must be `<smtp_server>localhost</smtp_server>` when relaying through a Postfix on `127.0.0.1:25`. (Notable secondary effect: this was the root cause of the entire "email alerts don't work" session on 2026-09-02 — Postfix itself was fine the whole time.)
- **Debian 13 has no `/var/log/mail.log`.** Postfix logs go to the journal: `journalctl -u postfix -n 30` instead.
- **`xmllint` package name:** On Debian 12, the package is `libxml2-utils`, not `xmllint`. The binary is still `xmllint` after install.
- **ossec.conf edits via dashboard:** The Wazuh dashboard editor returns 200 on save but may silently strip XML on re-render. For multi-block edits, prefer SSH + sed/nano.
- **Wazuh-logtest decoder mismatch — affects FIM syscheck and windows_eventchannel.** Paste a one-line synthetic JSON event into `wazuh-logtest` and it goes through the generic `json` decoder, NOT the event-specific decoder. This affects:
  - `windows_eventchannel` — rules 91822-series, system/security audit rules will not fire. The winevtchannel plugin decoder that parses `{"win":{...}}` raw events does NOT run under logtest; the generic json decoder wins its prematch.
  - **FIM syscheck** — a synthetic `{"syscheck":{"path":"/x.php","event":"added"}}` decodes via `json`, not the FIM decoder, so `if_sid 550/554` child rules never trigger.

  Phase 3 will be empty in both cases; the test proves nothing. The rule may be correct and the decoder test simply invalid.

  **Best practice:** paste the real raw log line the manager received — from email alert "Portion of the log(s)", from an archive (`zgrep`), or from the alert's `full_log` field in `/var/ossec/logs/alerts/alerts.json`. Phase 2 must show the intended decode path (`windows_eventchannel`, `syscheck_event_json`, etc.) for the test to be valid.

  **Sub-case: `if_sid` children of stock Sysmon rules (92910, 92900, 92920, 92213, etc.)** — even with a real raw line, logtest decodes EventChannel JSON via the generic `json` decoder (the `windows_eventchannel` plugin decoder only runs in production, not under logtest). The `json` decoder does NOT assign the `sysmon_event_10` / `sysmon_event_11` groups, so the stock parent rule never fires, and the `if_sid` child never matches. Phase 2 shows `name: json` (correct), Phase 3 is empty (parent not matching). This is expected and proves nothing about the child rule.

  **When logtest cannot validate the chain — Python regex verification + production proof.**
  Instead of fruitless logtest attempts, decompose the validation:
  (1) Confirm the child rule's `<field name="win.eventdata.sourceImage" type="pcre2">` regex matches the actual decoded field value. Extract the decoded value from a production alert's `win.eventdata.<field>` (available in alerts.json or the dashboard), then verify with Python:
  ```python
  import re
  # regex as written in the Wazuh XML attribute — backslash-per-backslash
  rx = r'(?i)AppData\\Local\\Programs\\t3code\\'
  path = r'C:\Users\JustinJames\AppData\Local\Programs\t3code\T3 Code (Beta).exe'
  print('match:', bool(re.search(rx, path)))
  ```
  (2) Confirm the stock parent rule fires on this event in production (proven by a past alert).
  (3) Confirm the child rule loaded clean (no warnings in `ossec.log` naming its ID).
  (4) Restart, then wait for the next occurrence — if the parent would have fired but no alert arrived, the child suppressed it.

  **When no raw line is available** (alerts.json has no `full_log` key, archives disabled with `<logall>no</logall>`), there is no way to exercise the eventchannel decoder in logtest — reconstructing `{"win":{...}}` from `d['data']` always hits the generic json decoder. **Fallback: production validation only.** Restart with the final rule, then verify by monitoring alerts.json for the next matching event. Wait until a matching event would have occurred, confirm no new alerts for the suppressed pattern while non-matching variants of the same parent rule still fire.

  **For Sysmon `if_sid` children specifically, the production-only fallback is the only path** — logtest fundamentally cannot test the parent→child chain for stock Sysmon rules even with a real raw line. Do not spend time iterating on logtest attempts. Skip straight to: regex-verify the child's `<field>` pattern in Python, confirm the parent fires in production, then deploy and wait.

  **When reconstructing from `d['data']` for other JSON decoders** (not eventchannel), use `json.dumps(d['data'], separators=(',',':'))` — default `json.dumps` adds spaces after colons/commas, which can break decoder prematches that expect compact JSON.
- **PowerShell 4104 / rule 91822 false positive (Defender for Endpoint):** Scripts at `C:\ProgramData\Microsoft\Windows Defender Advanced Threat Protection\DataCollection\` are benign telemetry collection (`GetProductsInformationsFromFiles.ps1`, ETW provider `Microsoft.Windows.Sense.CollectionEtw`). They use `Invoke-Command` to call internal function references, not remote execution. Suppress with `<if_sid>91822</if_sid>` + `<field name="win.eventdata.path">Windows Defender Advanced Threat Protection\\DataCollection</field>` in `local_rules.xml`. See `references/powershell-4104-triage.md`.
- **JSON decoder is automatic:** Wazuh's built-in JSON decoder handles all Graph API responses. No custom decoder needed for cloud API logs.
- **`<disabled>` tag rejection (multi-module gotcha):** Several Wazuh modules flat-out reject `<disabled>no</disabled>` as a child element, despite the docs showing it. Affected modules include `<ms-graph>`, `<office365>`, and `<sca>`. You'll see `WARNING: (1230): Invalid element in the configuration: 'disabled'.` in journalctl. This also applies to child elements like `<indexer.disabled>`. **Fix:** For `<ms-graph>`, move `disabled="no"` to the opening tag attribute instead. For `<office365>` and `<sca>`, remove the `<disabled>` line entirely — the module is enabled by default. Always validate the full config with `xmllint --noout /var/ossec/etc/ossec.conf` and check `journalctl -u wazuh-manager --since "1 min ago"` after restart.
- **Role mapping 500/400 trap (SSO setup):** When creating a role mapping via Wazuh dashboard (Indexer management → Security → Roles mapping), the UI shows **AxiosError 500** but the actual API returns **400 Bad Request**. Check `/var/ossec/logs/api.log` for the real response. The most common cause: the POST to `/security/rules` is missing a `role_ids` reference because the user didn't select a role from the dropdown in the form. **Fix:** Before creating the role mapping, ensure the role itself exists (create it first under Indexer management → Security → Roles), then in the mapping form explicitly select the role from the dropdown before clicking Save.
- **`<auth>` block does NOT support `<enabled>`:** The `<auth>` element only accepts `<disabled>no</disabled>` to enable authentication — writing `<enabled>yes</enabled>` causes `wazuh-authd` to fail immediately with `ERROR: (1230): Invalid element in the configuration: 'enabled'.` and prevents the manager from starting. Fix: `sed -i 's|<enabled>yes</enabled>|<disabled>no</disabled>|' /var/ossec/etc/ossec.conf` (pipe delimiter avoids `/` escaping in XML tags).
- **ossec.conf comment corruption:** The file's opening `<!--` comment block can get mangled by bad copy/paste or partial overwrites. Common symptoms:
  - `xmllint` error: `Start tag expected, '<' not found` + shows `g!--` — the initial `<` is missing (starts with bare `--`)
  - `xmllint` error: `Double hyphen within comment` — the comment's closing `-->` is truncated to `--` (missing `>`)
  - **Diagnose** with: `head -c 50 /var/ossec/etc/ossec.conf | xxd | head -3` — hex dump shows exactly what's at byte 0
  - **Fix missing `<`:** `sed -i '1s/^--/<\\!--/' /var/ossec/etc/ossec.conf`
  - **Fix missing `>`:** `sed -i '5s/^--$/-->/' /var/ossec/etc/ossec.conf` (adjust line number to match)
- **`--` in XML comment body causes parse failure:** The XML spec forbids the string `--` (double hyphen) *anywhere* inside a `<!-- -->` comment, even if it's not near the closing `-->`. Common case: writing `--noout` or `--recursive` in a CLI example inside a comment block. Python's xml.etree and xmllint both reject it. **Fix:** Replace double hyphens with a single hyphen or use `&ndash;` entity. Always `xmllint`-validate ossec.conf after editing comments that contain CLI flags with `--`.

- **`<sca>` uses `<enabled>yes</enabled>`, NOT `<disabled>no</disabled>`.** Wazuh rejects `<disabled>` inside `<sca>` with warning 1230. The module is enabled by default; omit the `<disabled>` line entirely.

- **`queue_size` is a plain event count (no suffix), 1–100000.** Do not append `KiB`, `K`, or any unit suffix. Wazuh doc example: `20000`.

## Verification

```bash
# Module running without errors
grep "ERROR\|CRITICAL" /var/ossec/logs/ossec.log | grep -E "azure|graph|office|aws-s3" | tail -5

# No ERROR lines in latest cycle at all
grep "ERROR" /var/ossec/logs/ossec.log | grep -v "old_error_pattern" | wc -l

# Module completed latest run
grep "Finished\|Module finished" /var/ossec/logs/ossec.log | tail -3
```

## Reference Files

- `references/rootcheck-rule510-triage.md` — Complete triage workflow for rootcheck rule 510 alerts: Linux hash comparison + package verification + strings analysis, Windows ADS enumeration + Intune artifact recognition, local rule suppression examples, and safety net guidance.
- `references/powershell-4104-triage.md` — PowerShell Event 4104 / rule 91822 false positive triage: Defender for Endpoint DataCollection script identification, wazuh-logtest procedure (real event JSON, not synthetic), suppression rule template, dashboard queries for non-experts.
- `references/suppression-abuse-hardening.md` — Suppression rule hardening against attacker abuse: analysisd.c level-0 break-before-correlation mechanics, `<ignore>` cross-host trap, anchored full-path vs keyword matching, `\\{1,2}` Sysmon backslash encoding, independent verification workflow against real alert corpus with spoofed negatives, correlation-rule tuning with narrow child classifiers (never blanket suppress), and `<field>` AND semantics from sources.
- `references/entra-id-graph-setup.md` — Full Entra ID Graph API setup: credential format, JSON field maps, error patterns (400/403), and complete custom rule set (IDs 101000-101099) from the NOMMA deployment.
- `references/office365-wodle-setup.md` — Office 365 Management Activity API wodle config: subscription types, API permissions, credentials format, dashboard location.
- `references/sso-rolemapping-debug.md` — Google/SAML SSO role mapping 500/400 diagnostic: API log analysis, missing role selection fix, and verification.
- `references/cisco-umbrella-s3-setup.md` — Cisco Umbrella DNS/Proxy log integration: S3 bucket setup (Cisco-managed and self-managed), wodle config, IAM credential setup, custom rule set (IDs 101100-101199), field reference, and troubleshooting.
- `references/docker-container-monitoring.md` — Docker host monitoring via the `docker-listener` wodle: discovery-scoping checklist (agent present? docker.sock perms? DOCKER_HOST? running containers? manager reachability), the exact wodle block, built-in vs custom rules, and manager-side verification steps.
- `references/docker-group-push-troubleshooting.md` — "config fixed but still no docker events": stale `merged.mg` regeneration trap, case-sensitive group dir location, agent group-membership check, and a re-test that proves events actually flow.
- `references/fim-hash-detection.md` — FIM/syscheck hash-based malware detection: full rule table (IDs 102000-102099), Windows agent paths, deployment procedure, testing steps, and troubleshooting for the NOMMA deployment.
- `references/email-alerts-level-13.md` — Email alerts for level >= 13: Workspace SMTP relay (IP-allowlist, no credentials) vs Postfix SASL, `email_alert_level` config, maild port-25/no-auth constraint, phased pilot verification, and troubleshooting map.
- `references/windows-client-agent-conf.md` — Two-group Windows 11 agent.conf design (staff full / student noise-tuned): channel table with volume estimates, Security XPATH filter snippet, Sysmon ID tuning per group, audit policy/PS logging/Sysmon Intune prerequisites, pilot sequence.
- `references/sysmon-intune-win32-deployment.md` — Sysmon Intune Win32 app: package contents, install/uninstall PowerShell scripts, Intune command fields, detection rule (file exists + custom PS variant against `C:\Windows\Sysmon-config.xml`), Sysinternals logo URL, K-12 description strategy (do not advertise the security system), rollout notes.
- `references/update-malware-iocs-cdb-pipeline.md` — CDB update script (`update-malware-iocs.sh`): consuming grammar/decoder contract, safe fetch→validate→atomic-replace build flow, the REAL MalwareBazaar **quoted-CSV** schema (`#`-prefixed comment header, `first_seen_utc`, `", "` separators, `"n/a"` cells) and the quote-aware awk that parses it, collapse-gate pitfalls, and fixture-based validation.

- `references/user-gated-windows-detection.md` — User-gated Windows detection (4688/Sysmon parent rule with UPN regex, installer child rule, SYSTEM-exclusion). MsiInstaller 1033-no-user constraint, cadet-IT role.
- `references/keyless-threat-intel-cdb-feeds.md` — NOMMA threat-intel phase (Feodo C2 IPs / URLhaus domains / ThreatFox): keyed-vs-keyless feed decomposition, Phase-2 plan facts, runbook path, parent-ID grep gate.
- `references/upgrade-and-password-management.md` — Full upgrade recipe (order, apt commands, backups, dashboard re-import, agent upgrade) and password reset recipe (keystore sync, single-user vs change-all, API users, half-applied failure recovery).

## Scripts

- `scripts/ads-audit-action1.ps1` — Action1-compatible PowerShell script to enumerate NTFS alternate data streams in a target directory, report stream names/sizes, and dump contents of non-standard streams. For deploying Windows ADS investigation across remote endpoints via Action1 script runner.
- `scripts/file-forensics-action1.ps1` — Action1-compatible PowerShell script to collect SHA256 hash + Authenticode signature + file version info from a file path on a remote endpoint. For Wazuh false-positive verification: confirms a binary is signed by its claimed publisher and produces a hash for VirusTotal cross-check. READ-ONLY, never modifies the target file. Default path is Admin By Request Shell.exe; override by pasting a file path in Action1's Parameters field.

## Related Skills

- **`infrastructure-guide-authoring`** — writing multi-section IT guides to the vault, companion to this for documentation output
- **`vault-note-capture`** — formatting rules for vault notes (frontmatter, tiered highlights, tag-balance check)
- **`zabbix-monitoring`** — companion monitoring platform at NOMMA