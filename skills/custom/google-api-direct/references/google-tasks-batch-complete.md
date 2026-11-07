# Google Tasks — Batch Complete by Natural Language Description

> **Use case:** User says "I did X, Y, Z" — fuzzy-match those to active Google Tasks and mark them complete in one pass.

## Pattern (single-list default)

1. Fetch all active (incomplete) tasks (see **Task list discovery** below for multi-list setups).
2. For each item the user said they did, find matching task(s) by keyword overlap.
3. Mark matched tasks as `status: "completed"`.
4. Report what was completed and what remains.

## Task list discovery

Users with Eisenhower Matrix setups (🔴 Do First, 🟢 Schedule, 🟡 Delegate, ⬜ Eliminate) or other custom lists will **not** have tasks in `My Tasks`. Always discover the target list(s) first:

```python
tasklists = service.tasklists().list().execute()

# Option A: Search across ALL task lists
all_active = []
list_map = {}  # list_id -> list_title
for tl in tasklists.get("items", []):
    list_map[tl["id"]] = tl["title"]
    tasks = service.tasks().list(
        tasklist=tl["id"],
        showCompleted=False,
        showHidden=False,
        maxResults=100,
    ).execute()
    for t in tasks.get("items", []):
        all_active.append({**t, "_list_id": tl["id"], "_list_title": tl["title"]})

# Option B: Find a single quadrant list by emoji prefix
def find_quadrant_list(tasklists, quadrant_emoji="🟢"):
    """Find a task list by emoji prefix, e.g. 🟢 Schedule."""
    for tl in tasklists.get("items", []):
        if tl["title"].startswith(quadrant_emoji):
            return tl["id"]
    return None

schedule_id = find_quadrant_list(tasklists, "🟢")
```

Then pass the discovered list ID to the `batch_complete_tasks_by_description` function below instead of a hardcoded `my_tasks_id`.

## Fuzzy-match strategy (keyword overlap)

```python
def find_matching_tasks(user_description, active_tasks):
    """Return tasks whose titles contain significant keywords from the description."""
    # Tokenize the user's description into significant keywords (skip stopwords)
    stopwords = {'the', 'a', 'an', 'for', 'with', 'on', 'at', 'to', 'in', 'and', 'or', 'of', 'up', 'i', 'my', 'do', 'get', 'set', 'new'}
    desc_lower = user_description.lower()
    good_keywords = [w for w in user_description.lower().split()
                     if len(w) > 2 and w not in stopwords
                     and not w.isdigit()]
    
    matches = []
    for task in active_tasks:
        title_lower = task['title'].lower()
        score = sum(1 for kw in good_keywords if kw in title_lower)
        if score >= 1:
            matches.append((task, score))
    
    # Sort by best match first, return unique
    matches.sort(key=lambda x: -x[1])
    seen_ids = set()
    unique = []
    for task, score in matches:
        if task['id'] not in seen_ids:
            seen_ids.add(task['id'])
            unique.append(task)
    return unique
```

### Why `score >= 1` works
Google Tasks titles are typically specific enough that a single matching keyword (e.g. "longs" → "Mrs. Long's PC", "jackson" → "mrs.jackson", "obsidian" → "Obsidian web desktop") correctly identifies the target. False positives are rare because the task list is scoped to what the user was working on.

### Key stopwords to filter
- Generic verbs: `get`, `set`, `do`, `fix`, `make`, `put`, `add`
- Articles/prepositions: `the`, `a`, `an`, `in`, `on`, `at`, `to`, `for`
- Pronouns: `my`, `your`, `our`, `i`, `we`
- Numbers: the digit 1, 2, 3 etc trigger false matches in task titles

If a single user description matches multiple tasks (e.g. "setup staff laptops" might match both "New Staff Setup" and "Get Mr. Jacob's new PC ready"), return all of them — the user likely means they completed all related subtasks.

## Full workflow (Python)

```python
def batch_complete_tasks_by_description(service, tasklist_id, descriptions):
    """
    descriptions: list of natural-language strings from the user.
    Returns: (completed_count, remaining_count, completed_titles)
    """
    # 1. Fetch active tasks
    tasks = service.tasks().list(
        tasklist=tasklist_id,
        showCompleted=False,
        showHidden=False,
        maxResults=100,
    ).execute()
    active = tasks.get('items', [])
    
    # 2. Match and complete
    completed_ids = set()
    completed_titles = []
    
    for desc in descriptions:
        matched = find_matching_tasks(desc, [t for t in active if t['id'] not in completed_ids])
        for task in matched:
            t = service.tasks().get(tasklist=tasklist_id, task=task['id']).execute()
            t['status'] = 'completed'
            service.tasks().update(tasklist=tasklist_id, task=task['id'], body=t).execute()
            completed_ids.add(task['id'])
            completed_titles.append(task['title'])
    
    # 3. Report what remains
    remaining = [t for t in active if t['id'] not in completed_ids]
    return len(completed_ids), len(remaining), completed_titles
```

## Example output format

```
✅ Completed 10 tasks

### Just finished
| Task | Status |
|:-----|:------:|
| Install Zabbix on Mrs. Long's PC | ✅ |
| New Staff Setup | ✅ |
| ...

### Still remaining (N tasks)
| Task | Due |
|:-----|:---:|
| Wipe M.2 drive for Cube | Today |
| ...
```

## Pitfalls

- **Duplicate matching** — A single user description shouldn't mark *every* related-sounding task. The keyword scoring + stopword filtering keeps precision reasonable. If a description matches >3 tasks, consider asking the user to clarify rather than auto-completing.
- **"Eat something × 3"** — Google Tasks doesn't support counts. If the user says they ate, only complete one instance of duplicate tasks.
- **Rate limits** — Each complete requires a GET + UPDATE = 2 API calls per task. For large batches (>20 tasks), the script may take a few seconds.
- **Hidden tasks not updated** — `showHidden=False` by default. If a task is hidden in the UI (collapsed/archived section), it won't be found and won't be completed. Use `showHidden=True` if user reports items that aren't showing up.