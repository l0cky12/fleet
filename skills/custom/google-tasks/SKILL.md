---
name: google-tasks
description: "Use when operating on Google Tasks (create/add, list, delete, complete, move)."
version: 1.0.0
author: Nous Research
license: MIT
platforms: [linux, macos, windows]
required_credential_files:
  - path: google_token.json
    description: Google OAuth2 token with the tasks scope
metadata:
  hermes:
    tags: [Google, Tasks, ToDo, OAuth, API]
---

# Google Tasks

List, hard-delete, and complete tasks on a user's Google account through the
Google Tasks v1 API. This is the correct skill for operating on a to-do list
(Eisenhower lists, personal tasks, etc.). It complements the `google-workspace`
skill, whose bundled `list_tasks.py` can list tasks but whose main body does not
document the write operations.

## When to Use

- The user asks to create, list, hard-delete, complete, move, or otherwise modify tasks on a
  Google account (personal or work to-do list, Eisenhower lists, etc.).
- Any Google Tasks v1 write operation, especially the delete-vs-complete
  distinction (hard delete vs mark done vs trash).
- This applies to the native Google Tasks product, not Tasks embedded in other
  apps.

## Credentials

- The token file is named per account: `google_token_<account>.json`.
  - Personal: `google_token_personal.json`
  - Work: `google_token_work.json`
- Default lookup path: `$HERMES_HOME/google_token_<account>.json`, falling back
  to `~/.hermes/google_token_<account>.json` then `~/.hermes/google_token.json`.
  If a profile-local copy exists it may be used instead — confirm which file is
  actually being read before writing.
- Required scope: `https://www.googleapis.com/auth/tasks` (read+write). A
  read-only `tasks.tasklists + tasks` scope can cause `403 Insufficient
  Permission` on writes.
- **Scope check must be token-by-token, not account-by-account.** On this
  machine (verified 2026-09-01), `google_token_personal.json` has the `tasks`
  scope but NOT `calendar` — so Tasks operations succeed while Calendar
  operations on the same account 403. Never assume a token grants a scope
  because its account is "supposed to" have it; print the scopes from the token
  file (`json.load(...)['scopes']`) before choosing a credential for a new API.

## Core operations

- **List tasklists**: `svc.tasklists().list(maxResults=100)`
- **List tasks in a list** (include completed & hidden): use
  `showCompleted=True, showHidden=True` and paginate via `nextPageToken`.
  Filter out entries with `deleted=True`.
- **HARD delete** (remove permanently): `svc.tasks().delete(tasklist, task)`
  — this permanently removes the task; it is NOT the same as marking complete.
- **Complete**: `svc.tasks().update(tasklist, task, body=...)` with
  `status="completed"` in the body.
- **Move** a task to a different list:
  `svc.tasks().move(tasklist=src_tl, task=tid, destinationTasklist=dst_tl).execute()`.
  `move()` is a dedicated API (not `update`), so it keeps title/notes/due
  automatically — it does NOT hit the PUT-replace pitfall above. Still verify by
  re-fetching the task from the DESTINATION list (title/notes/due intact) and by
  confirming it no longer appears in the source list. A task with no due date
  stays due-less across a move. Apply the same exact-title guard as completion:
  abort on 0 or multiple matches. When the user names the destination by words
  ("put this under not urgent but important"), map the phrase to the emoji list
  per `references/eisenhower-selection.md`.

- **Create/Insert a task** (via `tasks().insert(tasklist, body)`):
  There is no direct tool or CLI to CREATE a Google Task in this environment.
  Use the Python googleapiclient approach via `google-api-direct` skill or
  the verified recipe at `references/orchestrator-insert-recipe.md`.

  1. Enumerate live tasklists to get current list IDs — the 🟡 Important + Not
     Urgent list is the safe default for work/infrastructure tasks.
  2. Before creating, search the target list for an active equivalent task (same
     title) and update it rather than duplicate.
  3. Write a short insert script to a safe scratch location (workspace dir, not
     profile-protected dirs), run it, then `rm` it.
  4. Always re-read the inserted task to verify: exact target list ID, non-empty
     `title`, `status == "needsAction"`, and intended `due` date.

  **Due-date timezone: UTC midnight lands a day early for this user.** The API
  stores `due` as an instant, and the client shows it in the user's local zone
  (America/Chicago, UTC-5/-6). Never emit `YYYY-MM-DDT00:00:00.000Z` for an
  all-day task — that instant is 19:00/18:00 the PREVIOUS local day, so "due
  tomorrow" renders as yesterday. Send the date-only form `YYYY-MM-DD` (Google
  treats it as all-day on that date) or local midnight with the offset
  (`YYYY-MM-DDT00:00:00-05:00`). When verifying, re-check the `due` the API
  reports in local terms — echoing back the timestamp you sent proves nothing.

  **Garbled speech-to-text Eisenhower input.** The user often dictates through
  speech-to-text, producing literal-typographic forms like "important nto urgent"
  or "important not to urgent". These all mean **🟡 Important + Not Urgent**, not
  the literal spelling. Map confidently:
  - "important + urgent" / "urgent + important" → 🔴
  - "important but not urgent" / "important not urgent" / "important nto urgent" → 🟡
  - "urgent but not important" / "not important but urgent" → 🔵
  - "not important + not urgent" / "neither" → ⚪
  
  If the user says "add a task sto my google taks list under important nto urgent",
  the tasklist is 🟡 Important + Not Urgent; decode the garbling without asking.

  The Python API approach (not a tool call) is the only reliable write path for
  create/insert. See `google-api-direct` skill and
  `references/orchestrator-insert-recipe.md`.

## Matched-by-title guard

Before any delete/complete, match the target task by EXACT title inside the
correct tasklist, then print/confirm the id and current status before mutating.
Never modify based on title alone without confirming the exact string and list.

  For cross-list duplicates, session context may disambiguate — see
  `references/orchestrator-complete-recipe.md` § Session-context disambiguation.

## ⚠️ CRITICAL PITFALL: update() is PUT, it REPLACES the whole task

`tasks().update()` (and `tasks().patch()`) fully replaces/overwrites the task
resource with the body you send. If you send only
`{"id": ..., "status": "completed"}`, **the task title is wiped to empty** —
you get a completed task with a blank name. This is silent and only visible on
re-read.

To complete a task while preserving its title, EITHER:
1. Fetch the full current task first, then rebuild the body:
   ```python
   cur = svc.tasks().get(tasklist=tl_id, task=tid).execute()
   cur["title"] = "Send Alex $60"     # ensure title is set
   cur["status"] = "completed"
   for k in ("kind", "etag", "selfLink", "webViewLink", "position", "updated"):
       cur.pop(k, None)                # drop server-managed fields
   svc.tasks().update(tasklist=tl_id, task=tid, body=cur).execute()
   ```
2. Or always send a body that explicitly includes `title` alongside `status`.

## Scratch helper scripts: where to write them

When operating via a headless scripting agent/subagent, writes to profile-managed
areas under `/home/liam/.hermes/profiles/<name>/` will be **blocked** by the
protected-agent-instruction-file guard (it fires an approval prompt a headless
subagent cannot answer). This silently kills the whole flow.

Safe scratch locations: the workspace directory (`/home/liam/*.py` on host,
`/workspace/*.py` on WebUI container), and the venv dir if one exists. The
profile-managed directory (`~/.hermes/profiles/<name>/`) is guard-protected and
blocks headless writes — do not write helpers there.

Token files live at `/home/hermeswebui/.hermes/google_token_<account>.json` on
the WebUI container, `/home/liam/.hermes/google_token_<account>.json` on the
host. Probe for them at runtime before hardcoding a path:

```python
candidates = [
    "/home/hermeswebui/.hermes/google_token_personal.json",
    "/home/liam/.hermes/google_token_personal.json",
    os.path.expanduser("~/.hermes/google_token_personal.json"),
]
token_path = next((p for p in candidates if os.path.exists(p)), None)
```

Run helpers with whatever python has `googleapiclient` available (`python3` or
a venv python). If none does (the documented google-workspace venvs can arrive
broken), build a throwaway venv with `uv` and install `google-api-python-client`
into it rather than hand-fixing the venv — see
`references/orchestrator-insert-recipe.md`. `rm` helpers afterward.

## Verification (required after every change)

Re-read the affected tasklist(s) and confirm:
- Inserted tasks report the exact target list, non-empty exact `title`,
  `status == "needsAction"`, and intended `due` date.
- Deleted tasks no longer appear anywhere in the active list (and elsewhere).
- Completed tasks report `status == "completed"` AND still have a non-empty
  `title` (the PUT-wipe bug is only caught if you check the title too).

## Recurring tasks

Google Tasks API task resources do not provide a native recurrence rule. When a
user asks for a repeating Google Task:

1. Create and verify the initial task occurrence normally.
2. Use an external scheduler to create future occurrences, with an exact
   title+due idempotency check before every insert.
3. If the scheduler rejects week units such as `6w`, do not silently degrade to
   a one-shot `42d` job. Use a supported recurring cadence plus a calendar-date
   alignment guard (for example, run weekly and act only when days since an
   anchor date is a positive multiple of 42), or another scheduler that supports
   the interval exactly.
4. Verify the scheduler is truly recurring after creation; inspect its persisted
   schedule and repeat mode. A parsed duration can still default to `once`.
5. Keep recurrence anchored to a calendar date in the user's timezone rather
   than the scheduler creation timestamp when the request says “tomorrow” or
   names a due date.
6. Do not report the task operation complete while the initial insert is still
   delegated in the background. Wait for the result and independently read back
   the exact task before claiming completion.

See `references/recurring-task-scheduling.md` for a reusable six-week pattern.

## See also
- `google-api-direct` skill — Python googleapiclient approach for APIs the
  google-workspace CLI doesn't cover. Includes Tasks create/insert recipes
  and verified token-handling boilerplate. Use when no direct tool exists
  for a Google Tasks operation.
- `google-workspace` skill — Gmail/Calendar/Drive/Sheets/Docs; ships a
  `list_tasks.py` that can enumerate tasks but does not document these writes.
- `references/orchestrator-insert-recipe.md` — verified recipe (venv path,
  token path, Eisenhower list IDs, insert snippet) for adding a task from the
  orchestrator session on this machine. Watch the substring-match pitfall when
  selecting the red vs white Eisenhower list.
- `references/orchestrator-complete-recipe.md` — verified recipe for completing
  a task by title (search all lists, exact-match the stored title, abort on 0
  or multiple hits, PUT-with-full-body, re-verify). Includes typo/duplicate
  pitfalls from real runs.
- `references/eisenhower-selection.md` — decision table for picking which
  Eisenhower list a new task belongs in (task type → emoji list mapping,
  default rules, NOMMA IT convention).