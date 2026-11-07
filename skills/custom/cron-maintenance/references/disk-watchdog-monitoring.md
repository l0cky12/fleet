# Disk Watchdog Monitoring

## When to Use

Create a no_agent cron script that checks disk usage and reports cleanup candidates when a threshold is breached. Runs silently (exits 0) below threshold; at or above threshold, produces a structured report of what can be cleaned.

## Script Template

```bash
#!/usr/bin/env bash
# Disk watchdog: silent below THRESHOLD% used, report above it.
THRESHOLD=${THRESHOLD:-90}
pct=$(df -P / | awk 'NR==2 {gsub("%",""); print $5}')
[ "$pct" -lt "$THRESHOLD" ] && exit 0

echo "DISK WARNING: / is ${pct}% full --- time to clean some stuff."
echo
echo "=== Filesystems ==="
df -h --output=source,fstype,size,used,avail,pcent,target -x tmpfs -x devtmpfs -x squashfs 2>/dev/null
echo
echo "=== Biggest dirs under /home/liam (top 15) ==="
du -xh --max-depth=2 /home/liam 2>/dev/null | sort -rh | head -15
echo
echo "=== Old projects (subdirs of Projects untouched 30+ days, by size) ==="
find /home/liam/Projects -mindepth 1 -maxdepth 1 -type d 2>/dev/null | while read -r d; do
  newest=$(find "$d" -type f -mtime -30 -print -quit 2>/dev/null)
  [ -z "$newest" ] && du -sh "$d" 2>/dev/null
done | sort -rh | head -15
echo
echo "=== Safe-to-clear caches (sizes) ==="
for c in \
  /home/liam/.cache \
  /home/liam/.npm \
  /home/liam/.local/share/Trash \
  /var/cache/apt \
  /home/liam/.hermes/profiles/*/cache \
  /home/liam/.hermes/logs \
  /tmp; do
  [ -d "$c" ] && du -sh "$c" 2>/dev/null
done
echo
echo "=== node_modules not touched in 30 days (safe to rm, reinstall anytime) ==="
find /home/liam/Projects /home/liam/Resource -type d -name node_modules -prune -mtime +30 2>/dev/null -exec du -sh {} \; 2>/dev/null | sort -rh | head -10
echo
echo "=== Journal/log size ==="
journalctl --disk-usage 2>/dev/null
echo
echo "Review the above. Nothing has been deleted --- approve individual removals."
```

## Key Patterns

### Env-var threshold override for testing
```bash
THRESHOLD=${THRESHOLD:-90}
# Test at lower threshold: THRESHOLD=1 bash /path/to/script
```

Lets you trigger the report output without filling the disk: set THRESHOLD=1 or 5 and the script fires immediately.

### Silent-exit pattern for cron
`exit 0` below threshold means the cron job produces zero output on healthy systems. Keeps logs clean and avoids false-positive deliveries.

## Hermes Cron Registration

Register as a no_agent job (script-only, no LLM inference):

```bash
hermes cron create '*/30 * * * *' \
  'Disk usage monitor --- runs every 30 minutes' \
  --name 'disk-watchdog' \
  --no-agent --script 'disk-watchdog.sh' \
  --deliver local
```

No_agent recommended: the script produces deterministic output; LLM inference adds failure modes (model drift, provider changes) with no benefit.

## Verification

1. Test standalone: `THRESHOLD=1 bash ~/.hermes/scripts/disk-watchdog.sh` --- confirm it prints the full report.
2. Confirm script exists at the no_agent path: `~/.hermes/profiles/<profile>/scripts/disk-watchdog.sh` (not `~/.hermes/scripts/`).
3. After cron registration, check `hermes cron list` for schedule + `no_agent: true`.
4. Run once: `hermes cron run <job-id>`; check output in `cron/output/<job-id>/`.
5. If CLI fails, verify in jobs.json: `grep disk-watchdog ~/.hermes/cron/jobs.json`.

## Pitfalls

- **sudo -n in scripts**: `sudo -n du ... | sort | head` --- the pipe's last command (`head`) succeeds even if `sudo -n` fails (password required), so the `||` fallback never fires. Run `du` directly as the file owner; no sudo needed for the user's own files.
- **Biggest dirs output empty**: A `find -newermt '-30 days'` branch that exits 0 with no output before the real scan can short-circuit showing results. Prefer a two-find approach (check recent, check all, subtract) for stale-project detection.
- **Script placement**: no_agent scripts resolve relative to `~/.hermes/profiles/<profile>/scripts/`, not the global `~/.hermes/scripts/`. Place them there.
- **Threshold env var propagation**: Hermes cron passes the gateway process environment to the spawned script. Always use `THRESHOLD=${THRESHOLD:-90}` in the script body rather than hardcoding the value, so the default applies when no env var is set.

## Related

- cron-maintenance SKILL.md: Backup Git Script Pattern section for another no_agent script template.
- cron-maintenance references/no-agent-delivery-errors.md: delivery troubleshooting for no_agent jobs.