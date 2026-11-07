# Wazuh dashboard performance diagnosis

Class of problem: the Wazuh dashboard is up and serving HTTP, but login/pages are slow
and some loads time out. **Not** `ERR_CONNECTION_REFUSED` or `"not ready yet"` — those
are the down-state class with a separate runbook.

**Why login and pages are both slow:** login authenticates against the indexer security
plugin, then the Wazuh plugin calls `getPatternList` and loads saved objects; every
dashboard widget sends indexer queries. Degrade the indexer and both slow down.

## Ranked causes (most likely first)

| # | Cause | Mechanism | Confirm command | Bad vs healthy | Fix |
|---|---|---|---|---|---|
| 1 | Indexer JVM heap / GC thrash | STW GC pauses block auth and queries; requests exceed dashboard 30s timeout | `curl -sk $AUTH "$URL/_nodes/stats/jvm?pretty" | grep -E 'heap_used_percent|heap_max_in_bytes'` | heap_used ≥85% sustained, GC time >10% of uptime | 2.3 |
| 2 | Disk near flood-stage watermark | At 95% the indexer sets indices `read_only_allow_delete`; writes/merges stall | `df -h /var/lib/wazuh-indexer; curl -sk $AUTH "$URL/_all/_settings?filter_path=**.blocks.read_only_allow_delete" | grep -c true` | ≥90% data path, ≥95% flood-stage, read_only count > 0 | 2.1 → 2.2 |
| 3 | Index/shard explosion (no ISM) | More shards = more per-query work | `curl -sk $AUTH "$URL/_cat/shards?h=index,shard,prirep,state,node" | wc -l` | shards > 20×heap-GB, or indices > 200 | 2.6 |
| 4 | JVM swapping / no mlock | Heap pages swap to disk; GC and query latency spike | `grep VmSwap /proc/<pid>/status; free -m` | swap used >100 MB, mlockall:false, VmSwap > 0 | 2.4 |
| 5 | Replica mismatch (single node) | Unassigned replicas; queries fail/timeout | `curl -sk $AUTH "$URL/_cluster/health?pretty" | grep -E 'status|unassigned_shards'` | not green, unassigned > 0 | 2.5 |
| 6 | Host CPU/RAM over-subscription | Indexer+manager+dashboard compete on one host | `uptime; nproc; free -m; cat /proc/pressure/io` | load1 > 1.5×vCPU, PSI io avg10 > 20 | 2.8 |
| 7 | Manager queue / noisy agents | Ingest load starves search | `tail -n 500 /var/ossec/logs/ossec.log | grep -Ei 'queue.full|flood|discarded'` | discarded >0, "queue full" in log | 2.9, then 2.7 |
| 8 | Dashboard↔indexer latency/TLS | Each dashboard request adds TLS/hostname rounds | `curl -sk -o /dev/null -w 'ttfb=%{time_starttransfer}s total=%{time_total}s' $URL/_cluster/health` | ttfb >500 ms via dashboard hostname, <50 ms via localhost | 2.10 |
| 9 | Large monitoring/statistics indices | Home/overview queries large monitoring indices | `curl -sk $AUTH "$URL/_cat/indices?h=index,store.size&s=store.size:desc" | head -20` | `wazuh-monitoring-*` >50 GB or >50 M docs | 2.11 |
| 10 | External auth backend (LDAP/AD/SAML) — login only | Login POST waits on IdP; existing sessions browse fine | `time curl -sk -o /dev/null -w '%{time_total}' -X POST "$URL/_security/auth/login"` | login POST (>2s) slow while `_cluster/health` fast | 2.12 |
| 11 | Client network path (Tailscale relay/MTU) | Server healthy; browser downloads multi-MB bundles over lossy path | `tailscale status` from client; `ping -M do -s 1472 wazuh` | relayed path, high RTT/loss | 2.13 |

## Decision tree — branch in order

```
START: run the Phase 1 snapshot script (section below).
  read_only_allow_delete > 0 OR any data path ≥95%
    → DISK (2.1 → 2.2)
  heap_used_percent ≥85 sustained OR GC time >10% of uptime
    → HEAP (2.3); if VmSwap >0 also → SWAP (2.4)
  _cluster/health != green OR unassigned_shards >0
    → REPLICAS (2.5)
  shards > 20×heap_GB OR indices >200
    → SHARDS (2.6 + 2.1)
  load1 > 1.5×vCPU OR PSI io some avg10 >20
    → HOST (2.8 then 2.1)
  analysisd CPU >80% of one core OR discarded_count >0 OR "queue full" in log
    → QUEUE (2.9 first, then 2.7)
  indexer ttfb <100ms but dashboard total >2s, login POST fast
    → DASHBOARD CONFIG / MONITORING / CLIENT NET (2.10–2.13)
  login POST slow only, pages after login acceptable
    → EXTERNAL AUTH (2.12)
```

## Auth setup for curl commands

The Phase 1 script and all confirm commands need indexer credentials. The safest
paste path: set env vars once so no password lands in the script file.

```bash
export WAZUH_ADMIN_PW='your-secret'
# OR
export WAZUH_CERT=/path/to/client.pem
export WAZUH_KEY=/path/to/client-key.pem

AUTH=()
if [ -n "${WAZUH_ADMIN_PW:-}" ]; then
  AUTH=(-u "${ADMIN_USER:-admin}:${WAZUH_ADMIN_PW}")
elif [ -n "${WAZUH_CERT:-}" ]; then
  AUTH=(--cert "${WAZUH_CERT}" --key "${WAZUH_KEY:-$WAZUH_CERT}")
fi
```

## Phase 1 — one-shot read-only diagnostic script

Run as root on the Wazuh server. Every command is a read-only GET or status check.
No writes, no restarts, no index deletion.

```bash
#!/usr/bin/env bash
set -u
IDX="https://localhost:9200"
MAX=20
ADMIN_USER="${WAZUH_ADMIN_USER:-admin}"

AUTH=()
if [ -n "${WAZUH_ADMIN_PW:-}" ]; then
  AUTH=(-u "${ADMIN_USER}:${WAZUH_ADMIN_PW}")
elif [ -n "${WAZUH_CERT:-}" ]; then
  AUTH=(--cert "${WAZUH_CERT}" --key "${WAZUH_KEY:-$WAZUH_CERT}")
else
  echo "Set WAZUH_ADMIN_PW or WAZUH_CERT+WAZUH_KEY first" >&2; exit 2
fi

say(){ printf '\n===== %s =====\n' "$*"; }
q(){ curl -sk --max-time "$MAX" "${AUTH[@]}" "$@"; }

say "HOST"; uptime; nproc; free -m; cat /proc/pressure/io
say "DISK"; df -hP / /var/lib/wazuh-indexer /var/ossec 2>/dev/null; df -iP / /var/lib/wazuh-indexer 2>/dev/null
say "CLUSTER"; q "$IDX/_cluster/health?pretty"
q "$IDX/_cat/nodes?v&h=name,heap.percent,ram.percent,disk.used_percent,load_1m,shards"
say "JVM / GC"; q "$IDX/_nodes/stats/jvm?pretty" | grep -E 'heap_used_percent|heap_max_in_bytes|heap_used_in_bytes'
say "SIZE / SHARDS / THREAD POOL"
echo "indices=$(q "$IDX/_cat/indices?h=index" | wc -l)"
echo "shards=$(q "$IDX/_cat/shards?h=index,shard,prirep,state,node" | wc -l)"
echo "unassigned=$(q "$IDX/_cat/shards?h=index,shard,prirep,state,node" | grep -c UNASSIGNED)"
q "$IDX/_cat/indices?h=index,health,docs.count,store.size&s=store.size:desc" | head -30
q "$IDX/_cat/thread_pool/write,search?v&h=name,active,queue,rejected"
say "READ-ONLY BLOCK"; echo "count=$(q "$IDX/_all/_settings?filter_path=**.blocks.read_only_allow_delete" | grep -c true)"
say "MANAGER"; wazuh-control status 2>/dev/null | head -20
tail -n 200 /var/ossec/logs/ossec.log | grep -Ei 'queue|full|drop|discard|flood' | tail -20
say "DASHBOARD LOG"; journalctl -u wazuh-dashboard --since '30 min ago' --no-pager 2>/dev/null | grep -Ei 'error|timeout|circuit|slow|heap' | tail -20
say "LATENCY"; for u in "$IDX/_cluster/health" "https://localhost/"; do
  printf '%s -> ' "$u"; curl -sk --max-time "$MAX" "${AUTH[@]}" -o /dev/null -w 'code=%{http_code} ttfb=%{time_starttransfer}s total=%{time_total}s\n' "$u"
done
say "DONE"
```

## Phase 2 — fix order (change, blast radius, rollback)

| Step | Fix | Blast radius | Rollback |
|---|---|---|---|
| 2.1 | `POST /<index>/_close` oldest wazuh-alerts/archives beyond retention | Closed indices not searchable | `_open` each (reversible) |
| 2.2 | `PUT /_all/_settings {"index.blocks.read_only_allow_delete": null}` only after disk <90% | Re-enables writes | Re-apply block if needed |
| 2.3 | `/etc/wazuh-indexer/jvm.options`: set -Xms/-Xmx equal, = half host RAM | Indexer restart 30–90s | Restore previous file + restart |
| 2.4 | `bootstrap.memory_lock: true` + `LimitMEMLOCK=infinity` drop-in | Indexer restart; may fail if host can't lock | Remove both + `daemon-reload` + restart |
| 2.5 | `PUT _all/_settings {"index.number_of_replicas": 0}` + patch template | Single-node only, no redundancy lost | Back to 1 (yellow) |
| 2.6 | ISM policy: delete wazuh-alerts/archives after N days, attach to template | Old indices deleted irreversibly past the age | Detach/change age; deleted idx need snapshot |
| 2.7 | Raise `<queue_size>` (131072 max 262144) + analysisd queue_size keys | Manager restart, more RAM | Restore config + restart |
| 2.8 | Add vCPU/RAM to VM, or split components; target ≥4 vCPU/8 GB | VM reboot | Revert allocation |
| 2.9 | Raise syscheck freq, filter noisy event IDs, suppress low-value rules | Less data collected | Restore agent/manager config |
| 2.10 | `opensearch.hosts: ["https://localhost:9200"]` + timeout review | Dashboard restart only | Restore config + restart |
| 2.11 | Shorten monitoring frequency/retention in `wazuh.yml`, retire old monitoring indices | Less monitoring history | Restore wazuh.yml; old idx need snapshot |
| 2.12 | Fix IdP network path, raise timeout in opensearch-security/config.yml (back up first) | WRONG config locks all users — maintenance window | Restore config.yml + re-apply |
| 2.13 | Fix Tailscale direct path / MTU / wired connection | Brief reconnect | Revert MTU/firewall |

## Key thresholds

| Metric | Healthy | Warning | Bad / act |
|---|---|---|---|
| heap_used_percent | <60% | 60–85% | ≥85% sustained |
| Disk data path | <70% | 70–90% | ≥90% (high watermark), ≥95% (flood-stage) |
| Shard count | <20×heap_GB | ... | >20×heap_GB |
| Index count | <200 | 200–400 | >400 |
| load1 | <1.0×vCPU | 1.0–1.5×vCPU | >1.5×vCPU |
| PSI io some avg10 | <10 | 10–20 | >20 |
| Indexer request TTFB | <50 ms (localhost) | 50–500 ms | >500 ms |
| dashboard request total | <1 s | 1–2 s | >2 s |