# Profile Usage Audit

When the user asks "when was each profile last used" or "show profile activity", iterate every profile's isolated `state.db` file. The shared `~/.hermes/state.db` only knows about the current profile's sessions.

## Complete Audit Script

Run this as a single Python script via `terminal`. It queries every profile's `state.db`, extracts the latest session, last user message, and cross-references kanban task IDs.

```python
import sqlite3, os, time

profiles_dir = os.path.expanduser('~/.hermes/profiles/')
kanban_db = os.path.expanduser('~/.hermes/kanban.db')

# Pre-load kanban task titles for cross-reference
kanban_tasks = {}
if os.path.exists(kanban_db):
    try:
        conn = sqlite3.connect(kanban_db)
        cur = conn.cursor()
        cur.execute('SELECT id, title, body, assignee, status FROM tasks')
        for row in cur.fetchall():
            kanban_tasks[row[0]] = {'title': row[1], 'body': row[2] or '', 'assignee': row[3] or '', 'status': row[4] or ''}
        conn.close()
    except Exception:
        pass  # kanban DB may have different schema or be locked

profiles = sorted(os.listdir(profiles_dir))
results = []

for p in profiles:
    db_path = os.path.join(profiles_dir, p, 'state.db')
    if not os.path.exists(db_path):
        results.append({'profile': p, 'status': 'NO SESSION DATA (no state.db)', 'last': None})
        continue

    try:
        conn = sqlite3.connect(db_path)
        cur = conn.cursor()

        cur.execute('''
            SELECT started_at, title, message_count, model, end_reason, id
            FROM sessions
            WHERE message_count > 0
            ORDER BY started_at DESC
            LIMIT 1
        ''')
        row = cur.fetchone()

        if not row:
            results.append({'profile': p, 'status': 'NO SESSIONS (state.db empty)', 'last': None})
            conn.close()
            continue

        started, title, msg_count, model, end_reason, sid = row
        ts = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(started))

        # Get first user message for context of what the session was about
        cur.execute('''
            SELECT content FROM messages
            WHERE session_id = ? AND role = 'user'
            ORDER BY id ASC LIMIT 1
        ''', (sid,))
        first_msg = cur.fetchone()
        first_msg_text = first_msg[0][:300].replace(chr(10), ' ') if first_msg and first_msg[0] else ''

        # Get last user message for what the user last asked
        cur.execute('''
            SELECT content FROM messages
            WHERE session_id = ? AND role = 'user'
            ORDER BY id DESC LIMIT 1
        ''', (sid,))
        last_msg = cur.fetchone()
        last_msg_text = last_msg[0][:300].replace(chr(10), ' ') if last_msg and last_msg[0] else ''

        # Cross-reference kanban task IDs in the first user message
        kanban_context = ''
        import re
        task_match = re.search(r't_([a-f0-9]+)', first_msg_text)
        if task_match:
            task_id = 't_' + task_match.group(1)
            if task_id in kanban_tasks:
                k = kanban_tasks[task_id]
                kanban_context = f" [kanban: {k['title']} — {k['body'][:200]}]"

        conn.close()

        results.append({
            'profile': p,
            'status': 'active',
            'last': ts,
            'title': title or '(untitled)',
            'msg_count': msg_count,
            'model': model or '(inherited)',
            'end_reason': end_reason or '(ongoing)',
            'first_msg': first_msg_text,
            'kanban': kanban_context,
        })

    except Exception as e:
        results.append({'profile': p, 'status': f'Error: {e}', 'last': None})

# Print summary
print(f"{'Profile':<35} {'Last Used':<22} {'Model':<30} {'What For'}")
print(f"{'-'*35} {'-'*22} {'-'*30} {'-'*80}")

for r in sorted(results, key=lambda x: x.get('last') or '0', reverse=True):
    if r['status'] == 'active':
        context = r['first_msg'][:80] + r.get('kanban', '')
        print(f"{r['profile']:<35} {r['last']:<22} {r['model']:<30} {context[:80]}...")
    else:
        print(f"{r['profile']:<35} {r['status']:<110}")
```

## Output Interpretation

| Profile state.db status | Meaning |
|--------------------------|---------|
| Normal (session found) | Profile has been used. `started_at` is the last session's creation time. |
| `NO SESSIONS (state.db empty)` | Profile exists, config is valid, `state.db` was created on first launch but no session was completed/saved. |
| `NO SESSION DATA (no state.db)` | Profile has **never been launched** — `hermes --profile <name>` was never invoked. |

## Timestamp Handling

`started_at` is stored as a **Unix float** (seconds since epoch). Use `time.localtime(float_value)` to convert.

```python
ts = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(started))
```

## Session-to-Kanban Cross-Reference

Kanban tasks dispatched to profiles produce sessions whose first user message looks like:
```
work kanban task t_3ff3aefc
```

The kanban task DB at `~/.hermes/kanban.db` has a `tasks` table with columns:
`id, title, body, assignee, status, priority, created_by, created_at, started_at, completed_at, workspace_kind, workspace_path, branch_name, current_run_id, session_id, ...`

Task IDs that don't resolve in the kanban DB indicate completed/pruned tasks — the `session_id` in the row still links back to the profile's `state.db`. The session metadata survives even when the kanban task row is purged.

## Profile Sessions in the Shared DB

The shared `~/.hermes/state.db` has a `profile_name` column in its `sessions` table. However, this DB only contains sessions for profiles that were accessed **through this gateway instance**. Profiles running behind separate gateway processes (e.g., `hermes --profile <name> gateway run` launched independently) have their own isolated `state.db` that is NOT merged into the shared DB.

Always iterate per-profile `state.db` files for a complete picture.

## Example: Filtering Out Smoke Tests

Smoke test profiles (used only for merge-verification) produce sessions with 1-3 messages and no meaningful task context. Filter them out when reporting:

```python
# Skip smoke tests: sessions with <= 3 messages and keywords indicating test responses
smoke_keywords = ['smoke OK', 'reply exactly', 'harmless smoke', 'do not execute']
is_smoke = (r['msg_count'] <= 3 and any(k in r.get('first_msg', '').lower() for k in smoke_keywords))
```