# Usage Distribution Report

Use when asked for a **usage-distribution / 80-20 / "where does the activity live" report** across all of Liam's Hermes profiles — not just "which profile was last used". Combines per-profile volume, kanban dispatch, gateway timing, and a ranked 80/20 view.

Works on an installation with 20+ profiles, each with its own isolated `state.db` under `~/.hermes/profiles/<name>/state.db`. Read every DB with `sqlite3.connect('file:'+path+'?mode=ro', uri=True)` to guarantee read-only.

## Four-part output (label every finding)

1. **Per-profile usage table**: sessions, total messages, distinct models, last-used timestamp, titles of the 2 most recent sessions.
2. **Kanban dispatch table**: per-profile `task_runs` total / succeeded / failed / in-flight, last run.
3. **Gateway timing summary**: per-platform count, avg wall-clock, avg api_calls from `response ready:` lines.
4. **Ranked 80/20 list**: cumulative % of total messages by profile.

Tag each claim [CONFIRMED] / [INFERRED] / [ASSUMPTION]. Never dump raw secrets or full log bodies.

## Part 1 — Per-profile volumes

`state.db` schema: `sessions` (has `model`, `started_at`, `title`, `message_count`) and `messages`. Count messages with `SELECT COUNT(*) FROM messages` (note: may include archived/compacted rows — flag totals as slightly inflated / [INFERRED]).

**CRITICAL SCHEMA-VARIANCE PITFALL:** Older `state.db` files **do not have a `last_activity_at` column**. Querying it blindly raises `no such column`. Detect columns first and fall back:

```python
cols = [r[1] for r in cur.execute('PRAGMA table_info(sessions)')]
order = 'last_activity_at' if 'last_activity_at' in cols else 'started_at'
rec = cur.execute(
    f'SELECT id,title,started_at,{order},message_count,model '
    f'FROM sessions ORDER BY COALESCE({order},started_at) DESC').fetchall()
last = max(v for v in (rec[0][2], rec[0][3]) if v)   # newest of started/activity
```

**Distinct models pitfall:** `sessions.model` stores inconsistent slug spellings (bare `deepseek-v4-flash` vs provider-prefixed `deepseek/deepseek-v4-flash`, sometimes a `-0731` dated suffix). These are the same model recorded differently. Also pull `session_model_usage` for any models not in `sessions.model`. Count them, but note the dedup ambiguity. Some profiles store non-model names (e.g. a profile name in `model`) — don't trust every value as a real model slug.

**Titles:** most auto-generated session IDs are the only "title"; fall back to the id. Actual human titles (e.g. "Skill Bloat in Kanban Profiles", "Kanban task t_XXXX resolution") appear on kanban-dispatched / named sessions.

## Part 2 — Kanban dispatch

`task_runs` status values seen: `blocked, completed, crashed, done, ready, reclaimed, running, timed_out`. Map success = `completed`/`done`; **failure = `blocked`/`crashed`/`timed_out`/`reclaimed`**; `ready`/`running` = in-flight (a separate "other" bucket, not success).

**AGGREGATION PITFALL — the double-count bug:** Do NOT accumulate counts with separate `SUM(CASE...)` sub-queries over multiple `GROUP BY profile` iterations into one dict (loses the per-status→profile link and yields impossible numbers like `success > total`). Aggregate in **one pass**:

```python
agg = {}
for prof, status, cnt in cur.execute(
        'SELECT profile,status,COUNT(*) FROM task_runs GROUP BY profile,status'):
    d = agg.setdefault(prof, {'total':0,'succ':0,'fail':0,'other':0,'statuses':{}})
    d['total'] += cnt; d['statuses'][status] = cnt
    if   status in ('completed','done'): d['succ']  += cnt
    elif status in ('blocked','crashed','timed_out','reclaimed'): d['fail'] += cnt
    else: d['other'] += cnt
```

Then attach `MAX(COALESCE(ended_at,started_at))` per profile for last-run.

All `task_runs` in practice live in the **main** `~/.hermes/kanban.db`; boards under `~/.hermes/kanban/boards/*/kanban.db` (e.g. ccna, nomma, side-projects, `_archived`) typically have 0 runs. Check them all, but expect the main DB to hold everything.

**Dispatch-name pitfall:** `task_runs.profile` values may not match any live profile directory (e.g. `grace-hopper`, `richard-frynman`, `coder`, `writer` are experiment/renamed/deleted profiles). When profiling dispatch vs live profiles, note these as non-matching names. A high fail rate (>30%) flags a config/credential problem for that dispatch profile.

## Part 3 — Gateway timing

Parse `response ready:` lines across `~/.hermes/profiles/*/logs/gateway.log` **plus** the global `~/.hermes/logs/gateway.log` (the bulk of responses often live only in the global log; per-profile gateway logs are sparse, e.g. one profile carries 344 lines while most carry 0).

Format:
```
... response ready: platform=matrix chat=... time=178.5s api_calls=3 response=1938 chars
```

Regex per line:
```python
rgx = re.compile(r'response ready: platform=(\S+) .*? time=([\d.]+)s api_calls=(\d+)')
```

Group by `platform`; compute count, mean `time`, mean `api_calls`. `time` is wall-clock (includes any queueing), not pure model latency — say so.

## Part 4 — 80/20 ranking

Rank profiles by total message count descending; track cumulative % of the grand total. Report the "heavy N profiles → X% of usage" result and note the current-activity tier separately (compare last-used dates to find which profiles are still live vs dormant). Session count and message count give different lenses — report both; the orchestrator/parent profile commonly dominates sessions while a few specialists carry messages.
