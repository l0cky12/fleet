# Kanban Routing Diagnostics

When a profile has never received a kanban task, or when you need to understand why some profiles are dispatched and others aren't, use these scripts to inspect the kanban dispatch system.

## Prerequisites

- `~/.hermes/kanban.db` — SQLite database with tables `tasks`, `task_runs`, `task_events`
- Python 3 with `sqlite3` (stdlib)

## Script: Complete Kanban Dispatch Audit

```python
import sqlite3, os, time

kanban_db = os.path.expanduser('~/.hermes/kanban.db')
conn = sqlite3.connect(kanban_db)
cur = conn.cursor()

print("=" * 70)
print("KANBAN DISPATCH AUDIT")
print("=" * 70)

# 1. Pipeline health
print("\n--- Pipeline Health ---")
cur.execute('SELECT MAX(created_at) FROM tasks')
last_created = cur.fetchone()[0]
cur.execute('SELECT MAX(started_at) FROM task_runs')
last_run = cur.fetchone()[0]
cur.execute("SELECT COUNT(*) FROM tasks WHERE status NOT IN ('done','cancelled','archived')")
open_tasks = cur.fetchone()[0]

print(f"Last task created: {time.strftime('%Y-%m-%d %H:%M', time.localtime(last_created)) if last_created else 'never'}")
print(f"Last task run:      {time.strftime('%Y-%m-%d %H:%M', time.localtime(last_run)) if last_run else 'never'}")
print(f"Open tasks:         {open_tasks}")

# 2. Per-profile dispatch summary
print("\n--- Per-Profile Dispatch Summary ---")
cur.execute('''
    SELECT profile, COUNT(*) as total,
           SUM(CASE WHEN status IN ('done','completed') THEN 1 ELSE 0 END) as succeeded,
           SUM(CASE WHEN status IN ('blocked','crashed','timed_out','reclaimed') THEN 1 ELSE 0 END) as failed,
           MAX(started_at) as last_run
    FROM task_runs
    GROUP BY profile
    ORDER BY COUNT(*) DESC
''')
rows = cur.fetchall()
print(f"{'Profile':25} {'Total':6} {'OK':5} {'Fail':5} {'Fail%':7} {'Last Run':20}  Status")
print("-" * 80)
for r in rows:
    profile, total, ok, fail, last = r
    ok = ok or 0
    fail = fail or 0
    fail_pct = (fail / total * 100) if total > 0 else 0
    ts = time.strftime('%Y-%m-%d %H:%M', time.localtime(last)) if last else 'never'
    health = 'HEALTHY' if fail_pct < 30 else 'TROUBLED' if fail_pct < 60 else 'BROKEN'
    print(f"{profile:25} {total:6} {ok:5} {fail:5} {fail_pct:6.0f}% {ts:20} {health}")

# 3. Profiles with zero dispatch
print("\n--- Profiles with Zero Kanban Runs ---")
profiles_dir = os.path.expanduser('~/.hermes/profiles/')
all_profiles = sorted(os.listdir(profiles_dir))
dispatched = set(r[0] for r in rows)
never_dispatched = [p for p in all_profiles if p not in dispatched]
if never_dispatched:
    for p in never_dispatched:
        # Check if profile exists and has a description
        profile_yaml = os.path.join(profiles_dir, p, 'profile.yaml')
        has_desc = False
        if os.path.exists(profile_yaml):
            with open(profile_yaml) as f:
                content = f.read()
                has_desc = 'description:' in content and '...' not in content.split('description:')[1][:10]
        desc_status = 'has description' if has_desc else 'MISSING/BROKEN description'
        print(f"  {p:30} [{desc_status}]")
else:
    print("  (all profiles have at least one kanban run)")

# 4. Blocked/crashed tasks detail
print("\n--- Blocked/Crashed Task Details ---")
cur.execute('''
    SELECT t.id, t.title, t.assignee, tr.status, tr.last_heartbeat_at,
           tr.error
    FROM task_runs tr
    JOIN tasks t ON t.id = tr.task_id
    WHERE tr.status IN ('blocked','crashed')
    ORDER BY tr.last_heartbeat_at DESC
    LIMIT 20
''')
blocked = cur.fetchall()
if blocked:
    for r in blocked:
        err = (r[5] or '')[:120]
        ts = time.strftime('%Y-%m-%d %H:%M', time.localtime(r[4])) if r[4] else '?'
        print(f"  {r[0]:25} {r[2]:20} {r[3]:10} {ts:20} {err[:80]}...")
else:
    print("  (no blocked or crashed tasks — clean)")

conn.close()
```

## Key Kanban DB Tables

### `task_runs`

Records every dispatch attempt. Each row is one attempt to run a task on a specific profile.

| Column | Type | Meaning |
|--------|------|---------|
| `id` | integer | Auto-increment PK |
| `task_id` | text | Links to `tasks.id` (e.g., `t_3ff3aefc`) |
| `profile` | text | Profile name that ran the task |
| `step_key` | text | Workflow step (if part of multi-step) |
| `status` | text | `done`, `completed`, `blocked`, `crashed`, `timed_out`, `reclaimed`, `running` |
| `started_at` | float | Unix timestamp |
| `ended_at` | float | Unix timestamp |
| `error` | text | Error message (for `crashed`/`blocked` runs) |
| `summary` | text | Completion summary |
| `worker_pid` | integer | OS PID of the worker process |

### `tasks`

The task definition. Each row is one task on the kanban board.

| Column | Type | Meaning |
|--------|------|---------|
| `id` | text | `t_XXXXXXXX` unique ID |
| `title` | text | Task title |
| `body` | text | Full task description (what the worker reads) |
| `assignee` | text | Profile name assigned to run this |
| `status` | text | `triage`, `todo`, `ready`, `running`, `blocked`, `done`, `cancelled`, `archived` |
| `created_at` | float | Unix timestamp |
| `started_at` | float | When first dispatched |
| `completed_at` | float | When marked done |
| `last_failure_error` | text | Last error message for blocked tasks |
| `session_id` | text | Session ID in the profile's state.db |

## Routing Pipeline

1. User adds a goal or task → appears in `triage` status
2. Auto-decomposer (`kanban.auto_decompose: true`) picks triage items (up to `auto_decompose_per_tick` per tick)
3. Decomposer calls the LLM with `_build_roster()` — all profiles returned by `profiles_mod.list_profiles()` with their `description` field from `profile.yaml`
4. LLM returns a JSON task graph with assignees chosen by matching task descriptions to profile descriptions
5. Invalid assignees (profiles that don't exist) are rewritten to `default_assignee` (config `kanban.default_assignee` or the active profile)
6. Each child task is dispatched to its assigned profile's worker

## Common Failure Patterns

| Pattern | Signature | Fix |
|---------|-----------|-----|
| **Pipeline dry** | `open_tasks = 0`, last run > 7 days ago | Add triage goals |
| **Profile never dispatched** | Zero rows in `task_runs` for profile | No tasks matched its description. Generate tasks in its domain. |
| **High block rate** | >30% of runs are `blocked` | Check `last_failure_error` — likely model mismatch, missing credentials, or broken config |
| **High crash rate** | >30% of runs are `crashed` | Worker process died. Check state.db corruption, out-of-memory, or timeout. |
| **Missing profile.yaml** | Profile appears in `profiles_mod.list_profiles()` with `desc='...'` | Create a proper `profile.yaml` with a substantive description |
| **Description mismatch** | Profile has good description but zero runs | The description doesn't match any task types being generated. Broaden or clarify it. |

## Example: Identifying a Stalled Pipeline

```
=== Pipeline Health ===
Last task created: 2026-07-21 21:20
Last task run:      2026-07-21 21:21
Open tasks:         0
```

This means the kanban board has been completely idle for 9 days. No triage items exist, so no decomposition happens, so no profiles get dispatched. The fix is to add new goals or triage items.

## Example: Profile with Description Mismatch

```
=== Per-Profile Dispatch Summary ===
Profile                      Total    OK  Fail  Fail%         Last Run          Status
security-engineer               14     9     5    36% 2026-07-21 18:23  HEALTHY
...
azure-infra-engineer             0     0     0     0%               never  (never dispatched)
```

`azure-infra-engineer` has a good description ("Design, deploy, and manage Azure infrastructure...") but zero kanban runs. The task types generated during the work burst (Wazuh, certs, RBAC, credentials) never matched an Azure infrastructure profile. The profile is correctly configured and ready — it just needs tasks that fit its domain.