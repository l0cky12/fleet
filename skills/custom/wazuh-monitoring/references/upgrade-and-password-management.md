# Wazuh Upgrade & Password Management

## Upgrade (all-in-one or single-host central components)

Order is fixed and version-matched: **indexer → server (manager) → dashboard → agents**. All central components must be the identical version including patch. The manager must always be same-or-newer than agents. There is NO downgrade from 4.12+ (Lucene) — snapshot/backup the VM before starting.

### Prepare

1. Backup configs to preserve customizations: `/etc/wazuh-indexer/` (esp. `jvm.options` if heap tuned), `/etc/wazuh-dashboard/opensearch_dashboards.yml`, `/var/ossec/etc/ossec.conf`.
2. Export dashboard saved objects: **Dashboard management → Saved objects → Export all** (ndjson).
3. Ensure exactly one repo line in `/etc/apt/sources.list.d/wazuh.list`:
   ```bash
   echo "deb [signed-by=/usr/share/keyrings/wazuh.gpg] https://packages.wazuh.com/4.x/apt/ stable main" > /etc/apt/sources.list.d/wazuh.list
   apt-get update
   ```
   Overwrite with `>` — `tee -a` on repeated runs duplicates the line and produces "configured multiple times" warnings.

### Execute

```bash
# Indexer first (on manager node: stop filebeat + dashboard while indexer rolls)
systemctl stop filebeat wazuh-dashboard
apt-get install wazuh-indexer && systemctl restart wazuh-indexer

# Manager
apt-get install wazuh-manager && systemctl restart wazuh-manager
# ossec.conf is NOT overwritten by upgrade; new-version parameters must be added manually.

# Dashboard
apt-get install wazuh-dashboard
# verify /etc/wazuh-dashboard/opensearch_dashboards.yml ssl key/cert paths still match /etc/wazuh-dashboard/certs/
systemctl restart wazuh-dashboard

# Agents (remote, from manager)
/var/ossec/bin/agent_upgrade -a <agent_id>   # or run with no -a for the all-agents prompt
```

### Verify

```bash
dpkg -l | egrep 'wazuh-manager|wazuh-indexer|wazuh-dashboard|filebeat'  # all ii, same version
systemctl is-active wazuh-manager wazuh-indexer wazuh-dashboard filebeat
curl -k https://127.0.0.1:55000          # API responds
/var/ossec/bin/agent_control -l          # agents reconnected
```

### Pitfalls

- **`wazuh-manager` systemd `TimeoutSec=45` default kills slow starts** (indexer warming, large ruleset load). `apt-get install` appears to hang, package configure never finishes, dashboard shows "No API available" (login page loads — that does NOT prove the platform is healthy). Fix: `systemctl edit wazuh-manager` → `[Service] TimeoutStartSec=300 TimeoutStopSec=300`, `systemctl daemon-reload`, restart, `dpkg --configure -a` to finish the interrupted configure.
- **Logging in to the dashboard after upgrade ≠ healthy platform** — the dashboard can serve its login page while the manager API is down. Verify per above, not by eye.
- **Pin the repo after a deliberate upgrade** (`sed -i "s/^deb /#deb /" /etc/apt/sources.list.d/wazuh.list && apt update`) so routine `apt upgrade` doesn't move Wazuh mid-cycle.
- Manual plugins (e.g. hand-installed dashboard plugins) are not updated by the package; remove/reinstall them or the dashboard can fail to start.

## Password management

### Reset the indexer admin user (dashboard login)

```bash
/usr/share/wazuh-indexer/plugins/opensearch-security/tools/wazuh-passwords-tool.sh -u admin -p 'NewP4ssw*rd'
```

Password rules: 8–64 chars, upper + lower + digit + one of `.*+?-`.

The `admin` indexer user is also the credential Filebeat and the manager use to talk to the indexer, so after a successful change, on every manager node:

```bash
echo 'NewP4ssw*rd' | filebeat keystore add password --stdin --force
echo 'NewP4ssw*rd' | /var/ossec/bin/wazuh-keystore -f indexer -k password
systemctl restart filebeat wazuh-manager
filebeat test output   # expect: talk to server... OK (not 401)
curl -k -u admin:'NewP4ssw*rd' https://localhost:9200   # expect 200/JSON, not 401
```

All-in-one: the tool auto-updates dashboard/Filebeat where possible; still rerun the keystore sync + verification — it is the only reliable proof.

### Other accounts are separate

- `kibanaserver` — dashboard↔indexer backend. Changed via the tool's own options; `opensearch-dashboards-keystore` holds it if password is in the keystore.
- `wazuh` / `wazuh-wui` — Wazuh server API users (wazuh-wui is what the dashboard uses to talk to the manager API; stored plaintext in `/usr/share/wazuh-dashboard/data/wazuh/config/wazuh.yml`). API passwords change only with `-A/--api` and require the current API admin credentials (`-au`, `-ap`); default initial creds are `wazuh`/`wazuh` on a fresh install.
- `-a/--change-all` rotates everything and prints random passwords ONCE on screen — they are not recoverable afterwards. Prefer single-user `-u/-p` for a targeted reset.

### Half-applied failure — "Could not load the changes"

Symptom sequence: `INFO: Updating the internal users.` → `INFO: A backup ... saved in /etc/wazuh-indexer/internalusers-backup.` → `INFO: The filebeat.yml file has been updated ...` → `ERROR: Could not load the changes.`

Mechanism: the tool writes the new hash to the on-disk `internal_users.yml` and rewrites Filebeat config BEFORE the `securityadmin` push to the live cluster. If the push fails (indexer busy/unreachable, cert path mismatch), the running indexer keeps the OLD password in memory while local files already hold the NEW one — auth can break for old and new credentials simultaneously, and `filebeat test output` shows `401 Unauthorized`.

Recovery (do NOT re-run the tool blindly):

```bash
systemctl status wazuh-indexer --no-pager          # confirm indexer up
/usr/share/wazuh-indexer/bin/indexer-security-init.sh   # push on-disk security config incl. new hash to live cluster
# then sync keystores to the intended new password and restart (commands above)
filebeat test output
```

Rollback file if needed: `/etc/wazuh-indexer/internalusers-backup/` (pre-change internal_users.yml). Check `/var/log/wazuh-indexer/wazuh-cluster.log` for `Authentication finally failed for admin` lines — they confirm a credential mismatch, not a config problem.
