# Read-Only Hermes Audit Probes

Copy-pasteable, read-only probes proven on a large multi-profile Hermes install (v0.19.x, ~26 profiles, canonical home `/home/liam/.hermes`). All commands read state without mutating anything. Evidence before/after tags: mark each finding [CONFIRMED]/[INFERRED]/[ASSUMPTION].

## 1. Locate the real home & profile layout FIRST

The layout is frequently non-obvious. There are TWO overlapping homes:

- Canonical/default home: `~/.hermes` (its `config.yaml`, `SOUL.md`, `state.db`, `kanban.db`).
- Per-profile homes: `~/.hermes/profiles/<name>/` — **this session's `$HERMES_HOME` points at a profile home, not the canonical one.**

```bash
echo "$HERMES_HOME"; realpath ~
ls -1d /home/liam/.hermes/profiles/*/ | wc -l   # profile count
find /home/liam/.hermes -maxdepth 4 -iname 'SOUL.md' -o -iname 'profile.yaml' | head
# Don't assume `~/.hermes/profiles/` is empty just because `ls` on the current profile's view is empty —
# resolve the real path first. A profile home contains nested `home/` + possibly a nested `hermes-agent/` checkout.
```

**Pitfall (verified):** an early `awk`-based check that `profile.yaml` descriptions were non-placeholder gave false "PLACEHOLDER" results for every profile. Reason: descriptions are **multiline YAML**, so a line-level grep `< 40 chars` mis-fires on the `description:` header line. Always parse with a real YAML loader:

```python
python3 -c "
import yaml, glob, os
for p in sorted(glob.glob('/home/liam/.hermes/profiles/*/profile.yaml')):
    n=os.path.basename(os.path.dirname(p))
    d=yaml.safe_load(open(p)) or {}
    desc=d.get('description','')
    flag='ok' if isinstance(desc,str) and len(desc.strip())>40 else ('SHORT' if desc.strip() else 'EMPTY/PLACEHOLDER')
    print('%s: %s'%(n,flag))
"
```

## 2. Skills snapshot overhead (biggest recurring cost lever)

The `.skills_prompt_snapshot.json` in a profile home holds the cached skills index injected every turn. Measure it:

```bash
python3 -c "
import json
d=json.load(open('/home/liam/.hermes/profiles/<profile>/.skills_prompt_snapshot.json'))
skills=d.get('skills',[]); cats=d.get('category_descriptions',{})
total=sum(len(str(s)) for s in skills)+sum(len(str(v)) for v in cats.values())
print('skills:', len(skills), '~', total//4, 'tokens/turn')
# Thresholds: >50 skills or >5K tokens = compress/prune. Lean floor ~3K tokens (name+desc only).
"
```

Also size the on-disk per-profile skill trees — bundled library copies get duplicated across every profile:

```bash
for d in /home/liam/.hermes/profiles/*/; do
  n=$(basename $d); echo "$n: $(find "$d/skills" -name 'SKILL.md' 2>/dev/null | wc -l)"
done
du -sh /home/liam/.hermes/profiles/*/skills 2>/dev/null | sort -rh | head
```

## 3. Per-profile usage from state.db

Each profile has its own `state.db`. Aggregate sessions/messages/models/last-used read-only:

```bash
for d in /home/liam/.hermes/profiles/*/; do
  n=$(basename $d); db="$d/state.db"; [ -f "$db" ] || { echo "$n NO-state.db"; continue; }
  python3 -c "
import sqlite3,time
c=sqlite3.connect('$db')
s,m,l=c.execute('SELECT COUNT(*),COALESCE(SUM(message_count),0),MAX(started_at) FROM sessions').fetchone()
print('$n','sessions=%d msgs=%d last=%s'%(s,m, time.strftime('%Y-%m-%d',time.localtime(l)) if l else 'never'))
"
done
```

Note: `COUNT(messages)` may include archived/compacted rows → message totals slightly [INFERRED]-inflated. Two schema generations exist (older state.db lack `last_activity_at`) — detect columns before referencing them.

## 4. Kanban dispatch health & stale-profile detection

All `task_runs` may live in ONE main `kanban.db` even when boards exist as separate DBs — check the main DB first, then boards.

```bash
python3 -c "
import sqlite3,os
c=sqlite3.connect('/home/liam/.hermes/kanban.db')
existing=set(os.listdir('/home/liam/.hermes/profiles'))
print('STALE profiles referenced in kanban:')
for (p,) in c.execute('SELECT DISTINCT profile FROM task_runs'):
    if p and p not in existing: print('  ', p)
print('--- dispatch success ---')
FAIL={'blocked','crashed','timed_out','reclaimed'}
for r in c.execute('SELECT profile,COUNT(*),SUM(CASE WHEN status IN (\"done\",\"completed\") THEN 1 ELSE 0 END),SUM(CASE WHEN status IN (\"blocked\",\"crashed\",\"timed_out\",\"reclaimed\") THEN 1 ELSE 0 END) FROM task_runs GROUP BY profile ORDER BY COUNT(*) DESC'):
    print('%s runs=%s ok=%s fail=%s'%r)
"
```

`grace-hopper`, `coder`, `writer`, `code-review`, `richard-frynman` are the classic leftover/renamed dispatches that no longer map to a live profile — they pollute the board and burn retries. Use `PRAGMA table_info(tasks)` before querying `last_failure_error` (column names differ between `tasks` and `task_runs`; `last_error` does not exist — it's `last_failure_error`).

## 5. Frozen cron detection

A profile's `cron/executions.db` reveals whether scheduled jobs are actually running. If `MAX(started_at)` is days old while `jobs.json` still lists jobs `enabled: True`, the owning gateway is stopped/restarting — config intent has drifted from reality.

```bash
python3 -c "
import sqlite3
c=sqlite3.connect('/home/liam/.hermes/cron/executions.db')
print('tables:', [r[0] for r in c.execute(\"SELECT name FROM sqlite_master WHERE type='table'\")])
for r in c.execute('SELECT job_id,status,started_at FROM executions ORDER BY rowid DESC LIMIT 5'):
    print(r)
"
```

Cross-check the owning process: `systemctl --user list-units --type=service | grep hermes` and `ps aux | grep hermes.*gateway`. A profile with `gateway_state.json` showing `"restart_requested": true` / `"gateway_state":"stopped"` explains frozen cron. Note some `-p default` processes are **dashboards** on ports, not gateways — read the full command line before labelling.

## 6. Secret exposure in state-snapshots / backups

`updates.pre_update_backup` and state-snapshot dirs copy `.env` and `auth.json` (live API keys / OAuth tokens) into snapshot directories on disk. Enumerate them (report presence + size + perms, never the values):

```bash
for f in /home/liam/.hermes/state-snapshots/*/.env \
         /home/liam/.hermes/state-snapshots/*/auth.json \
         /home/liam/.hermes/profiles/*/state-snapshots/*/.env; do
  [ -f "$f" ] && echo "SENSITIVE-FILE: $f ($(wc -c < "$f")B perms=$(stat -c%a "$f"))"
done
du -sh /home/liam/.hermes/backups/*.tar.gz /home/liam/.hermes/backups/*.zip 2>/dev/null
```

Flag as [HIGH] when present. Recommendation: encrypt/rotate old snapshots off disk or disable the pre-update backup; the risk is retention-on-disk, not current perms (usually 600).

## 7. Duplicated storage

A profile home frequently nests its own `hermes-agent` checkout (~4 GB) and its own `webui`/`node` — duplicating the canonical `/home/liam/.hermes` copies.

```bash
find /home/liam/.hermes -maxdepth 4 -type d -name 'hermes-agent'
du -sh /home/liam/.hermes/hermes-agent /home/liam/.hermes/profiles/*/hermes-agent 2>/dev/null
du -sh /home/liam/.hermes/profiles/orchestrator/* | sort -rh | head
```

## 8. Config override semantics — home vs profile (verified)

A profile's `config.yaml` merges over the home `~/.hermes/config.yaml` at the TOP-LEVEL key level. Two consequences routinely mislead audits:

- **`skills.disabled` is per-profile.** The home file's list applies to the **default** profile only; a named profile has its OWN `skills:` block (or none). Never conclude "skill X is disabled" from the home file when auditing a named profile — read that profile's `config.yaml`. Verified: `orchestrator` loads ~115 skills despite `/home/liam/.hermes/config.yaml` listing ~60 disabled; the orchestrator's own `skills.disabled` is just `["nano-pdf"]`. Check whether github/software-development skills actually load by looking at the profile's `.skills_prompt_snapshot.json`, not the home disable list.
- **`platform_toolsets` replaces, it does not merge.** A profile's `platform_toolsets` supersedes the home one at the whole-block level, so a profile can re-enable a toolset the home globally disabled (e.g. home `agent.disabled_toolsets` includes `computer_use`, yet `orchestrator`'s `platform_toolsets.cli` reloads it). For a tools-per-platform audit report the profile's list, not the home's.

For any setting you claim absent, check BOTH `~/.hermes/config.yaml` and `~/…/profiles/<p>/config.yaml` before reporting.

## 9. Log analysis and evidence verification patterns

### MCP server start confirmation

A config entry for an MCP server does not mean the server starts. Confirm separately:

```bash
grep "starting MCP server" logs/mcp-stderr.log | grep '<server-name>' | tail -3
grep "running on stdio\|Listening" logs/mcp-stderr.log | grep '<server-name>' | tail -3
```

A server that appears only in `starting MCP server` lines but never in `running on stdio` lines is restarting repeatedly (tool-call-per-spawn pattern) or failing — check for errors in the same log:

```bash
grep -A3 '<server-name>' logs/mcp-stderr.log | grep -viE '(starting|running|stdio)' | head -10
```

For package-based servers (`npx -y @scope/package`), verify the package exists:

```bash
npm view @scope/package 2>&1   # 404 = server never starts
```

**Pitfall:** A `401`/`404` in mcp-stderr.log may be the npm-registry probe output, not an auth error from the server itself. Always check context lines before classifying.

### Grep false-positive verification in error logs

When counting or investigating error numbers (401, 403, 500) from log files, never trust a bare `grep <number>` hit — inspect context lines first:

```bash
grep -B3 -A1 "401\|403" logs/mcp-stderr.log | head -20
```

Log filenames frequently embed status codes (e.g. `*_403Z-debug-0.log`), and a `grep "403"` on the line listing that filename produces a false positive. Common source: npm debug logs whose timestamp strings end in `403Z`.

**Rule:** A suspicious grep hit is a hypothesis, not a finding — verify with context lines before drawing conclusions.

### Pipeline exit-code trap

A shell pipeline `command1 | command2 | head` reports the exit code of the LAST command, not `command1`. Failure in an early stage is silently lost. Workarounds:

- Run each stage separately (the tools auto-truncate large output).
- Or check `PIPESTATUS[0]` after the pipeline.
- Or rely on output inspection: if the output visibly shows failure text, treat it as a fail regardless of the reported exit code.

In an audit context, prefer separate commands over pipelines — the risk of a silent middle-stage failure outweighs the convenience of one-liners.

### Log volume decomposition

When a log file is large, identify the dominant source before filing a `log size` finding:

```bash
# For mcp-stderr.log: which server produces the most lines?
grep -oE "mcp[^ ]*" logs/mcp-stderr.log | sort | uniq -c | sort -rn | head -5

# For errors.log: which error class dominates?
grep -oE "ERROR [A-Za-z._]+:[^ ]*" logs/errors.log | sort | uniq -c | sort -rn | head -5
```

A volume symptom (3.3 MB log) and its root cause (dead server, 6,153 retry lines) need separate remediation — fix the source first, then handle the accumulated size.

### Process-results as identity evidence

A profile's recorded work (in `logs/process-results/*.json`) may contradict its declared identity in `SOUL.md`. Check:

```bash
python3 -c "
import json, glob
for f in sorted(glob.glob('logs/process-results/*.json')):
    d=json.load(open(f))
    print(d.get('command',''), d.get('exit_code',''))
"
```

If the profile declares "backend only" but its recorded work includes frontend builds (`vite build`), UI frameworks, or design moves, the identity statement is inconsistent with practice.

### Cross-profile coupling probe

Config may reference absolute paths into other profiles' directories — a coupling defect that breaks isolation:

```bash
grep -rn "/home/.*/profiles/[^/]*/" config.yaml skills/ 2>/dev/null | grep -v home/.local/bin
```

Paths in `mcp_servers.command` or `args` that cross into another profile's `home/.local/bin/` make the audited profile dependent on that other profile's toolchain.

### Backup permission consistency

Check all backups for mode drift, not just the latest:

```bash
stat -c '%a %n' backups/config/*.bak.*
```

If older backups are world-readable (664) while newer ones are private (600), inconsistency indicates the permission practice was added later — apply the tighter mode retroactively.

## Pitfall summary

- **Never trust a line-grep for YAML structure** — parse with a YAML loader (multiline descriptions, arrays).
- **Resolve `$HERMES_HOME` before treating `~/.hermes/profiles/` as empty or whole.**
- **Schema drifts** across state.db files and kanban tables — `PRAGMA table_info` first.
- **Confirm a process's full argv before classifying** (dashboard vs gateway vs studio bridge).
- Read all probes with sqlite `mode=ro` or avoid cursors that write; never mutate during an audit.
