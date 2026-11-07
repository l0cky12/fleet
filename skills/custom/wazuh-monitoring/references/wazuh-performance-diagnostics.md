# Wazuh Indexer & Dashboard Performance Diagnostics

Distinguish **performance degradation** (slow login, slow page loads, timeouts while the service is up) from hard-down failures (ERR_CONNECTION_REFUSED, "not ready yet"). The existing `Dashboard Service Diagnostics` in the SKILL.md covers the latter. This reference covers the former.

## Symptom quick-sort

| Symptom | Likely root | Confirm with |
|---|---|---|
| Login slow, pages eventually load but sluggish | Indexer JVM heap thrashing, disk I/O saturation, or too many shards | `_nodes/stats/jvm` GC time, `iostat` iowait, `_cat/indices` count/store.size |
| Pages time out entirely | Indexer rejecting writes (disk watermark >95%), heap OOM, or deadlock | `_cluster/health` status=red, `_nodes/stats/jvm` `heap_used_percent` >85% |
| Some queries fast, some time out (intermittent) | GC stop-the-world pauses on indexer, or a burst of events hitting analysisd/receiver | `_nodes/stats/jvm` young+full GC count, `wazuh-analysisd` CPU % in `top` |
| Agent events visible but dash loads are painful | Manager-side queue backlog or too many shards in .wazuh-alerts-* indices | `_cat/indices?h=index,docs.count,store.size&s=index` — anything >100M docs

## Phase 1 — Read-only confirmations

### 1. Indexer JVM heap

Default `opensearch.yml` heap is **1 GB** (`opensearch.jvm.heapsize`). An all-in-one Wazuh with >500 agents will almost certainly need 4–8 GB.

```bash
export PW='<admin-pw>'

# Current heap usage
curl -sk -u admin:"$PW" 'localhost:9200/_nodes/stats/jvm?pretty' | grep -E 'heap_used_percent|heap_max|gc_|young|full'

# GC thrash — if 'collection_time' in ms is high relative to query latency, heap is too small
curl -sk -u admin:"$PW" 'localhost:9200/_nodes/stats/jvm?pretty' | jq '.nodes | to_entries[].value.jvm.gc'
```

**Bad:** `heap_used_percent` consistently >80%, GC collection counts climbing rapidly, `gc_*_time` large fractions of wall time.

**Healthy:** heap <60%, GC sweeps few and fast (milliseconds each).

**Fix:** edit `/etc/wazuh-indexer/opensearch.jvm.heapsize` — raise to 4G, restart `wazuh-indexer`.

### 2. Disk watermarks + I/O

Indexer goes read-only when any data path disk exceeds 95% (default watermark). Full GC with tight memory also hits swap, slamming the disk further.

```bash
df -h /
cat /etc/wazuh-indexer/opensearch.yml | grep -i watermark 2>/dev/null || echo "flood_stage is 95% (default)"
iostat -x 1 5
```

**Bad:** disk >85% used, iowait >30%, or swap significantly used (`free -m` shows swap >100 MB).

**Healthy:** disk <70%, iowait <10%, swap 0.

**Fix:** reclaim disk (rotate/delete old indices first), or add disk. If the VM has free RAM but swap is high, increase JVM heap instead.

### 3. Index / shard explosion

The default Wazuh index template creates one daily index per alert type. Without ILM/ISM rollover, a deployment >6 months can have 200+ shards. Indexer tries to preheat every shard on every query.

```bash
curl -sk -u admin:"$PW" 'localhost:9200/_cat/indices?v&s=store.size&h=index,health,docs.count,store.size'
curl -sk -u admin:"$PW" 'localhost:9200/_cat/shards?h=index,shard,prirep,state,docs,store'
```

**Bad:** >300 indices or **shard count exceeding 1000** on a small VM. Especially bad: >100M documents in `.wazuh-alerts-*` indices.

**Healthy:** <150 indices, <500 shards total, every `.wazuh-alerts-*` index <50 GB.

**Fix:** enable ISM rollover (Wazuh 4.6+) or manually delete/close old indices. OpenSearch docs recommend ≤3 shards per available heap-GB on the node. Set `index.number_of_shards: 1` for Wazuh/dashboard-only (no HA).

```bash
# List indices to delete (read-only preview)
curl -sk -u admin:"$PW" 'localhost:9200/_cat/indices?h=i,s&s=i' | grep "^\.wazuh"
# Then close or delete after a date cut: see Wazuh index-cli or manual curl
```

### 4. Manager pipeline saturation

Too many events per second (`analysisd` or `remoted` queue full) cause back-pressure on agents and delayed writes to the indexer.

```bash
top -b -n1 -p $(pgrep -d',' wazuh-analysisd wazuh-remoted) | grep wazuh
journalctl -u wazuh-manager --since "1 hour ago" --no-pager | grep -iE 'queue|queue full|analysisd.*error|discarded' | tail -20
head /var/ossec/logs/stats/totals/*/last-24h.log 2>/dev/null | tail -5
```

**Bad:** `wazuh-analysisd` CPU pinned at 100% on a single core (it's single-threaded), or "queue full" / "discarded" events in the journal.

**Healthy:** analysisd using <50% of one core, no queue drops.

**Fix:** reduce event rate — tighten sysmon configs, suppress high-volume agents via `<agent_queue_size>`, or add a second manager node for the sensitive channels.

### 5. Dashboard↔indexer latency

If they are on different hosts, TLS handshake or DNS adds visible lag. On an all-in-one (localhost), this is rarely a factor, but verify:

```bash
time curl -sk -u admin:"$PW" 'localhost:9200/_cluster/health?pretty' >/dev/null
# Should be <50 ms. >500 ms points to a deeper indexer issue.
```

## Decision tree

```
Run 1 (df -h / + iostat) → disk >85% or iowait >30%?
  ├─ YES → Indexer is thrashing on I/O. Check ISM retention next.
  └─ NO  →

Run 2 (_nodes/stats/jvm heap_used_percent) → consistently >80%?
  ├─ YES → JVM heap too small. Raise it.
  └─ NO  →

Run 3 (_cat/indices) → more than 300 indices or >1000 shards?
  ├─ YES → Shard explosion. Enable ILM/ISM rollover. Delete or close old indices.
  └─ NO  →

Run 4 (top wazuh-analysisd, journalctl queue) → analysisd >70% CPU or queue drops?
  ├─ YES → Agent flood or single-threaded CPU bound. Tune sysmon / agent configs.
  └─ NO  →

  If none of the above: check VM resources (RAM, CPU vCPU count, hypervisor overcommit).
  If all read OK but dashboard is still slow: check browser→dashboard HTTP latency (TLS, CDN, proxy).
```

## Fix order (least-disruptive first)

1. **Clone old indices** — close indices older than the retention policy (curl, Wazuh index-cli). No restart needed, instant relief.
2. **Raise JVM heap** (4 GB for 500+ agents) — restart wazuh-indexer (30s downtime).
3. **Enable ISM/rollover** policy — prevents daily-index explosion going forward. Hot rollover, no restart.
4. **Tune agent sysmon** — reduce event rate at source so analysisd stays under 1 core.
5. **Add disk / RAM / vCPU** only if nothing else fixes it.

## OpenSearch / Wazuh docs references

- Indexer heap sizing: https://documentation.wazuh.com/current/installation-guide/open-distro/installation.html (runtime section) and the Wazuh performance tuning guide: https://documentation.wazuh.com/current/user-manual/manager/manual-performance-tuning.html
- Disk watermark: OpenSearch docs, `cluster.routing.allocation.disk.watermark` (flood_stage = 95%)
- Index rollover / ISM: OpenSearch Index State Management — Wazuh 4.6+ ships ISM policies in the default template; earlier versions need manual setup.
- Shard count rule-of-thumb: OpenSearch recommends ≤3 shards per GB of heap available to a node.
