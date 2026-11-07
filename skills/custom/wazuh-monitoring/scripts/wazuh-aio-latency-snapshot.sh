#!/usr/bin/env bash
# wz-diag.sh - read-only Wazuh AIO triage snapshot. Nothing is written except /tmp.
# Usage:
#   export PW='<indexer admin password>'
#   export APIPW='<wazuh-wui password>'      # optional; only needed for the manager_status column
#   sudo -E bash wz-diag.sh
set -u
[ -z "${PW:-}" ] && { echo "set PW first: export PW='<indexer admin password>'"; exit 1; }
TS=$(date +%F-%H%M%S); LOG=/tmp/wz-diag-$TS.log; exec > >(tee -a "$LOG") 2>&1
echo "== Wazuh triage $TS on $(hostname) =="

echo; echo "== A. load / cpu / memory / swap =="
uptime; echo "cpus: $(nproc)"; free -m; vmstat 1 3 | tail -2

echo; echo "== B. disk / inodes =="
df -hT / /var /var/ossec 2>/dev/null | sort -u
df -i / 2>/dev/null | tail -1
command -v iostat >/dev/null && iostat -x 1 2 | tail -12 || echo "sysstat not installed"

echo; echo "== C. top cpu =="
ps -eo pid,pcpu,pmem,rss,etime,comm --sort=-pcpu | head -10

echo; echo "== D. services / restarts / oom =="
for s in wazuh-manager wazuh-indexer wazuh-dashboard; do
  echo "-- $s"
  systemctl show "$s" -p ActiveState -p NRestarts -p ActiveEnterTimestamp -p MemoryCurrent
done
journalctl -k --since "24 hours ago" --no-pager 2>/dev/null | grep -iE "out of memory|killed process" | tail -5

echo; echo "== E. indexer: heap, 15s GC delta, cluster, indices, shards =="
python3 - "$PW" <<'PY'
import sys, json, ssl, base64, time, urllib.request
pw = sys.argv[1]; ctx = ssl._create_unverified_context()
auth = "Basic " + base64.b64encode(("admin:" + pw).encode()).decode()
def g(p):
    r = urllib.request.Request("https://localhost:9200" + p, headers={"Authorization": auth})
    return json.load(urllib.request.urlopen(r, context=ctx, timeout=30))
def snap():
    out = {}
    for n in g("/_nodes/stats/jvm,os")["nodes"].values():
        nm = n["name"]
        out[(nm, "heap_used_pct")] = n["jvm"]["mem"]["heap_used_percent"]
        out[(nm, "heap_max_mb")] = n["jvm"]["mem"]["heap_max_in_bytes"] // 1048576
        out[(nm, "os_mem_pct")] = n["os"]["mem"]["used_percent"]
        for k, c in n["jvm"]["gc"]["collectors"].items():
            out[(nm, "gc." + k)] = (c["collection_count"], c["collection_time_in_millis"])
    return out
a = snap(); time.sleep(15); b = snap()
for k in sorted(a):
    if k[1].startswith("gc."):
        dc = b[k][0] - a[k][0]; dt = b[k][1] - a[k][1]
        flag = "  <-- STALL RISK" if (dc >= 2 or dt >= 1000) else ""
        print("  %s %s: +%d collections, +%d ms in 15s%s" % (k[0], k[1], dc, dt, flag))
    else:
        print("  %s %s=%s" % (k[0], k[1], a[k]))
h = g("/_cluster/health")
print("  cluster=%s nodes=%s unassigned=%s active_shards=%s" % (
    h["status"], h["number_of_nodes"], h["unassigned_shards"], h["active_shards"]))
idx = g("/_cat/indices?format=json&h=index,docs.count,store.size,pri,rep")
print("  index_count=%d" % len(idx))
big = sorted(idx, key=lambda i: int(i.get("docs.count") or 0), reverse=True)[:5]
for i in big:
    print("    big: %s docs=%s size=%s pri=%s rep=%s" % (
        i["index"], i.get("docs.count"), i.get("store.size"), i.get("pri"), i.get("rep")))
print("  shards_total=%d" % sum(int(i.get("pri") or 0) * (1 + int(i.get("rep") or 0)) for i in idx))
PY

echo; echo "== F. 60s per-hop sampler (run again while logging in from a browser) =="
TOK=""
if [ -n "${APIPW:-}" ]; then
  TOK=$(curl -sk -m 20 -u "wazuh-wui:$APIPW" -X POST https://localhost:55000/security/user/authenticate \
        | python3 -c 'import sys,json; print(json.load(sys.stdin).get("data",{}).get("token",""))' 2>/dev/null)
  [ -z "$TOK" ] && echo "  WARNING: no API token; manager_status column will be a fast 401 and proves nothing"
fi
for i in $(seq 1 12); do
  T1=$(curl -sk -m 30 -o /dev/null -w '%{time_total}' -u "admin:$PW" https://localhost:9200/_cluster/health)
  T2=$(curl -sk -m 30 -o /dev/null -w '%{time_total}' -H "Authorization: Bearer $TOK" https://localhost:55000/manager/status)
  T4=$(curl -sk -m 30 -o /dev/null -w '%{time_total}' https://localhost/app/login)
  echo "  $(date +%T) indexer=$T1 manager_status=$T2 dashboard=$T4"
  sleep 5
done

echo; echo "== G. manager daemons / queues / rule-load damage =="
/var/ossec/bin/wazuh-control status
du -sh /var/ossec/queue/db 2>/dev/null
grep -iE 'duplicate|if_sid|not found|will be ignored|unknown group|CDB' /var/ossec/logs/ossec.log 2>/dev/null | tail -20
echo "-- restart lines (correlate with slow windows in F) --"
grep -iE 'starting|started|reloading' /var/ossec/logs/ossec.log 2>/dev/null | tail -10

echo; echo "== H. logs =="
grep -iE 'timeout|429|too many|error' /var/ossec/logs/api.log 2>/dev/null | tail -15
journalctl -u wazuh-dashboard --since '24 hours ago' --no-pager 2>/dev/null | grep -iE 'slow|timeout|event loop|memory' | tail -15
journalctl -u wazuh-indexer --since '24 hours ago' --no-pager 2>/dev/null | grep -iE 'gc |heap|circuit_break|reject|watermark|merge' | tail -15

echo; echo "== I. settings =="
grep -rhE '^-Xm[sx]' /etc/wazuh-indexer/ 2>/dev/null | head
grep -nE 'timeout|checks\.|maxBuckets' /usr/share/wazuh-dashboard/data/wazuh/config/wazuh.yml 2>/dev/null | head
grep -vE '^[[:space:]]*#|^[[:space:]]*$' /var/ossec/api/configuration/api.yaml 2>/dev/null | head -20
echo; echo "== done: $LOG =="
