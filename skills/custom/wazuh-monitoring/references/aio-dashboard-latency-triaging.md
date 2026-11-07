# Wazuh all-in-one dashboard latency and timeout triage

For a single-node AIO (manager + indexer + dashboard on one host) whose dashboard logs in slowly or fails API calls with `timeout of 20000ms exceeded`.

## What the message is

`timeout of 20000ms exceeded` is the dashboard plugin's own **client** timeout (`timeout:` key in `/usr/share/wazuh-dashboard/data/wazuh/config/wazuh.yml`, default 20000; values under 1500 are ignored). The plugin aborts any manager-API call that has not answered in 20s. It names the request that was still outstanding — not the component that was slow. An indexer GC pause, a stalled analysisd, and an exhausted apid worker pool all render identically.

## External probe first (no host access)

From any peer, time both API surfaces and repeat 3+ times:

```
curl -sk -o /dev/null -w '%{time_connect} %{time_appconnect} %{time_starttransfer} %{http_code}' https://host/app/login
curl -sk -o /dev/null -w '%{time_connect} %{time_appconnect} %{time_starttransfer} %{http_code}' https://host:55000/
```

Rules:
- **Cold-start artifact:** a slow first hit after idle is TLS/thread-pool warm-up, not a fault. Warm samples are the truth — always re-probe before ranking.
- **401s prove nothing:** auth middleware returns 401 on both ports before any daemon call, so fast 401 numbers say nothing about analysisd, wazuh-db, or the manager behind them.
- **Fast warm probes + intermittent failure = periodic stall, not saturation.** Constant-saturation causes drop out of the ranking, and a single point-in-time snapshot will likely MISS an intermittent fault — plan repeated sampling plus journal correlation instead.

## Which hop owns the timeout

Login chain: browser → dashboard :443 → indexer security auth on :9200 → apid `POST /security/user/authenticate` on :55000 → fan-out (`/security/users/me`, `/manager/info`, `/manager/status`, `/manager/configuration`) → analysisd/remoted/wazuh-db over local unix sockets. Only **indexer, apid, analysisd** can manufacture 20s; fast idle probes on small requests already exclude the rest.

Ground truth before any host command: browser devtools, Network tab, filter `api`, log in, note which request is still pending when the toast appears. That single observation halves the ranked list.

## Ranked causes (confirm / threshold / fix)

1. **Indexer heap / GC stop-the-world.** AIO installs commonly run a 1 GB heap; login is the heaviest query fan-out the indexer sees. Confirm: heap delta over 15s from `/_nodes/stats/jvm` (script section E). Stall risk: >=2 old-gen collections or >=1s old-gen time in 15s; heap_used_pct >75 sustained. Fix: `-Xms` = `-Xmx` = min(half RAM, 4G) in `/etc/wazuh-indexer/jvm.options`, restart indexer. Swap turns a GC pause into a 20s stall.
2. **Index/shard explosion on daily `wazuh-alerts-*` / `wazuh-states-*`.** Search cost scales with shard count, not result size, so idle probes stay fast while real queries blow past 20s. Thresholds: >300 indices, >1000 shards on one node, unassigned >0; >100M docs in one alerts index. Fix: close/delete indices past retention first (instant, reversible, no restart), then verify the ISM policy actually runs. No-HA single node: 1 primary shard per index.
3. **analysisd stall during rule-reload churn.** analysisd is single-threaded; during full rule load its control socket stops answering `/manager/status` while apid's `authenticate` (handled entirely inside apid) still answers instantly — exactly one 20s timeout then apparent recovery. Fits: duplicate rule IDs, missing `if_sid` parents, missing CDB lists, unknown groups, recent restarts. Confirm: correlate stall windows with `Starting`/`Started` lines in `ossec.log` and service `NRestarts`; analysisd near 100% of one core after start. **Fix the ruleset BEFORE restarting — a restart alone just reopens the stall window.** Child rules must sort after their parents by filename across all rule dirs.
4. **apid auth-pool exhaustion.** `authentication_pool_size` defaults to 2 in `/var/ossec/api/configuration/api.yaml`; the login fan-out plus a slow manager call occupies both pool workers, producing a clean 20s ceiling and an instantly healthy retry. Confirm: 429s in `api.log`, `/manager/status` slow while indexer is fast and analysisd idle on the same sampler line. Fix: raise pool to 4-8, and cut `checks.maxBuckets: false` in `wazuh.yml` (one of the heaviest login queries).
5. **Dashboard Node event-loop blocking.** A slow aggregation blocks the proxied API calls too. Confirm: dashboard column slow while both backends are fast in the same line; `slow`/`event loop` warnings in the dashboard journal. Fix: trim plugin checks, saved objects, heavy visualizations; restart dashboard.
6. **Disk watermark / segment merges.** >85% stops shard allocation, >95% read-only; between those, merges and a cold page cache make searches intermittently slow. Confirm: `df` (script B), iowait >30%, threadpool rejections. Fix: free space by closing/deleting old indices, then fix retention.
7. **Tailscale MTU (ranked low).** `ping -M do -s 1300 <host>` from a peer; fragmentation failure at 1280-1400 bytes → set MTU 1280 on both ends. Only matches big-payload hangs with no backend evidence.

## Least-disruptive fix order

1. Close/delete indices past retention. No restart; instant relief if cause 2 is in play.
2. Raise the indexer heap (~30s indexer restart).
3. Repair the ruleset, then ONE clean manager restart.
4. Raise `authentication_pool_size`, disable `checks.maxBuckets`.
5. Fix the ISM policy so 1 and 2 stop recurring.

## Timeout is a measurement, not a fix

Set `timeout: 60000`, log in again: if the page then completes in 25-40s you have proved the call is slow but finite and can time it exactly in devtools. Revert afterwards.

## Decision tree (stop at the first hit)

- heap_used >75 or GC delta flagged → cause 1
- index_count >300 / shards >1000 / unassigned >0 → cause 2
- disk >85% or iowait >30% → cause 6 (plus 2)
- manager_status slow, indexer fast on the SAME sampler line, analysisd ~100% of one core or a restart line in that window → cause 3
- manager_status slow, indexer fast, analysisd idle, 429s in api.log → cause 4
- dashboard slow while backends fast → cause 5
- all four columns fast in both runs, browser still times out → the stall is shorter than the sample interval: resample at 1s during a live login while watching devtools, then consider 7, and reproduce pool exhaustion with 20 parallel curls to `/manager/status`.

## Running the snapshot

`scripts/wazuh-aio-latency-snapshot.sh` — read-only; writes only a log in /tmp. Run once quiet, then again while reproducing a slow login (the second run is what catches the intermittent fault). Needs `export PW='<indexer admin password>'`; `export APIPW='<wazuh-wui password>'` is optional and only enables the `/manager/status` column. Syntax-validated (bash -n + py_compile of its embedded python). No SSH to the host? The orchestrator probes externally and hands the user this script to run on the box; the specialist's job is the ranked diagnosis plus this snapshot, not host access.
