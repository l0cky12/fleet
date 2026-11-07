# Kanban Profile Routing — Discovery and Constraints

## How the Kanban Decomposer Discovers Profiles

The kanban decomposer (`kanban_decompose.py::_build_roster()`) calls `profiles_mod.list_profiles()` to discover all available profiles. For each profile, it reads the `description` field from `profile.yaml`.

### Consequence of missing `profile.yaml`

If a profile directory has **no `profile.yaml`** file, the `description` field is empty. The `list_profiles()` function returns `''` (empty string), and the decomposer's `_format_roster()` renders it as:

```
  - <profile-name> ⚠ undescribed: (no description; profile named '<profile-name>')
```

The `has_description` flag is `False`, which means:
- The decomposer LLM sees an empty description
- The LLM is less likely to route tasks to this profile
- The profile is effectively invisible to the routing system

**What `desc='...'` means:** When you query `read_profile_meta()` or `list_profiles()`, a missing `profile.yaml` shows as `desc='...'` (ellipsis). This is the fallback value when the file doesn't exist — it is NOT a valid description.

### `description_auto: false` vs `description_auto: true`

| Flag | Meaning | Describer behavior |
|---|---|---|
| `description_auto: false` | User-curated description | `profile_describer` refuses to overwrite without `--overwrite` |
| `description_auto: true` | Auto-generated description | `profile_describer` replaces freely on next `describe --auto` |
| Missing entirely | Treated as undescribed | `_format_roster()` shows `⚠ undescribed` |

The `profile_describer` (`profile_describer.py::describe_profile()`) checks:

```python
if existing.get("description") and not existing.get("description_auto") and not overwrite:
    return DescribeOutcome(canon, False, "profile already has a user-authored description")
```

This means a curated description (`description_auto: false`) is **protected** — the auto-describer won't overwrite it without explicit `--overwrite`.

### How the decomposer picks assignees

The decomposer LLM receives the full roster (name + description) and picks assignees by matching the task description to profile descriptions. The `_normalize_assignee_choice()` function then validates:

```python
if chosen not in valid_names:
    return default_assignee  # silently rewrites to fallback
```

This means:
- If the LLM picks a profile name that doesn't exist (e.g., typo, renamed profile), it's silently rerouted to the `default_assignee`
- If the LLM picks `null` or an empty string, same silent reroute
- The `default_assignee` is `orchestrator` (or the configured kanban.default_assignee)

## Critical Constraint: `delegate_task` Child Contexts Cannot Mutate Kanban

This is a hard runtime guard (`kanban_db.py::_assert_not_delegated_child_mutation()`):

```python
def _assert_not_delegated_child_mutation():
    raise PermissionError(
        "delegate_task child contexts cannot mutate Kanban tasks or boards"
    )
```

This means:
- Any profile running as a `delegate_task` child **cannot** create, modify, or delete kanban tasks
- This includes `hermes kanban create`, `hermes kanban decompose`, and direct DB writes via `kanban_db.py`
- The guard is enforced by checking the `HERMES_DELEGATION_PARENT` environment variable

**Workaround:** If you need to create a kanban task from a delegated context, you must either:
1. Use the orchestrator (non-delegated context) to create the task, then delegate the work
2. Directly insert into the kanban DB via raw SQLite (bypasses the guard but risks corruption)
3. Use `delegate_task` for the actual work and create the kanban task separately from the orchestrator session

## Profile Discovery: What `list_profiles()` Returns

`profiles_mod.list_profiles()` returns **all** directories under `/home/liam/.hermes/profiles/` that have a `config.yaml` (or the default profile). It does NOT filter by:
- Whether the profile has a `profile.yaml`
- Whether the profile has a `description`
- Whether the profile has a working model/provider
- Whether the profile symlink is broken

This means even incomplete profiles appear in the roster. The `valid_names` set includes all of them, so the decomposer can still route to them — the LLM just has less information to work with.

## Practical Implications

### When a profile is never getting kanban tasks

Check in this order:
1. Does the profile have a `profile.yaml` with a `description`? (If not, it's invisible to the LLM)
2. Does the description match the types of tasks being created? (The LLM routes by description match)
3. Is the profile in the `valid_names` set? (Run `list_profiles()` to check)
4. Has the kanban queue been empty? (No tasks = no routing at all)

### When a kanban task silently stays unassigned

Check:
1. Did the LLM pick a valid assignee? (Look at the task_runs table for the task)
2. Did `_normalize_assignee_choice()` silently reroute to `default_assignee`?
3. Is the `default_assignee` a profile that can actually do the work?

### When you can't create a kanban task

If you're running in a `delegate_task` child context, you can't mutate the kanban DB. Create the task from the orchestrator session first, then delegate the work.