---
name: google-api-direct
description: "Use Google APIs directly in Python (googleapiclient) or bash (curl+jq+openssl JWT) for APIs the google-workspace CLI wrapper doesn't cover — Tasks, People, Classroom, Admin SDK Directory, and any HTTP-based Google API."
version: 1.2.0
author: Hermes
license: MIT
platforms: [linux, macos, windows]
required_credential_files:
  - path: google_token_{account}.json
    description: Google OAuth2 token per account (e.g. google_token_personal.json, google_token_work.json)
    multi_account: true
metadata:
  hermes:
    tags: [Google, API, Tasks, OAuth, python, googleapiclient]
    related_skills: [google-workspace]
---

# Google API — Direct Client Access

Use the Google API Python client (`googleapiclient`) directly when the
`google-workspace` CLI wrapper doesn't cover the API you need.

## When to use this

The `google-api.py` script wraps Gmail, Calendar, Drive, Contacts, Sheets, and
Docs. For **any other Google API** (Tasks, People, Classroom, Admin SDK, etc.),
go direct with the Python client.

## Prerequisites

- **OAuth token(s)** at `~/.hermes/google_token_{account}.json` (e.g.
  `google_token_personal.json`, `google_token_work.json`). Set up via the
  `google-multi-account` skill's standalone re-auth script (see its
  `templates/reauth_custom_scopes.py`). **Note:** The bundled `setup.py` does
  NOT support `--account` despite what older docs stated — it always writes
  to `google_token.json`.
- **googleapiclient** installed in a venv (available at
  `/home/liam/.hermes/venvs/google-workspace/`)

## Account Selection

The google-workspace CLI script (`google_api.py`) supports `--account personal|work`
to select which token to use. **The setup script (`setup.py`) does NOT** — it has
a `TOKEN_PATH` naming collision that prevents multi-file routing. For custom-scope
multi-account auth, use the `google-multi-account` skill's `templates/reauth_custom_scopes.py`.

Behind the scenes, `--account` sets `GOOGLE_ACCOUNT` env var, which selects
`google_token_{account}.json`. When using the direct Python client approach
below, set the `GOOGLE_ACCOUNT` env var or use the `ACCOUNT` variable at the
top of your script to pick the right token file.

## General pattern

### Credential loading and refresh (multi-account aware)

```python
import json, os
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build

ACCOUNT = os.environ.get("GOOGLE_ACCOUNT", "personal")  # 'personal' or 'work'
TOKEN_PATH = f"/home/liam/.hermes/google_token_{ACCOUNT}.json"

with open(TOKEN_PATH) as f:
    token_data = json.load(f)

creds = Credentials.from_authorized_user_info(
    token_data, token_data.get("scopes", [])
)

if creds.expired and creds.refresh_token:
    creds.refresh(Request())
    with open(TOKEN_PATH, "w") as f:
        f.write(creds.to_json())
```

For the CLI scripts (google_api.py, setup.py), pass `--account personal|work`
instead of setting the env var manually — they handle it internally.

### Build a service for any API

```python
service = build("tasks", "v1", credentials=creds)
#         ^^^^^^^^^^^^^^^^  API name + version
```

Find the API name and version from the [Google API discovery
docs](https://developers.google.com/apis-explorer).

## References

- `references/google-tasks-api.md` — Google Tasks API: list task lists, list
  tasks, create/update/delete/complete tasks, clear completed.
- `references/google-tasks-bulk-reorganization.md` — Restructure an entire
  Tasks account (quadrant/category reorg): classify & move hundreds of tasks,
  quota/throttle/retry handling, and the undeletable default 'My Tasks' list.
- `references/email-to-task-bridge.md` — Idempotent, cron-safe Gmail→Tasks
  bridge pattern (two-token split, threadId dedup, notes-based re-check).
- `references/read-only-google-tasks-inventory.md` — Safe live task-list
  inventories: active-task filtering, due-date ordering, privacy, and evidence.
- `references/google-tasks-batch-complete.md` — Batch-complete Google Tasks by
  fuzzy-matching natural-language descriptions. For when the user says "I did X,
  Y, Z" and expects you to update their task list.
- `references/google-calendar-api.md` — Google Calendar API: all-day events,
  multi-day events, timed events, recurring short time blocks, list/search
  across calendars, update/delete, cross-person free/busy scheduling.
- `references/staff-agenda-calendar-filtering.md` — Filter mixed school/work
  agendas to explicitly all-staff entries before creating personal-calendar events.
- `references/token-recovery.md` — MCP server token recovery when the server's
  token.json expires with invalid_grant but the master token is still valid.
- `references/gmail-draft-workflow.md` — Create reply drafts in Gmail with
  user's formatting preferences (greeting, title, signature, draft-only).
- `references/gmail-body-extraction.md` — Full message body extraction when
  `google_api.py gmail get` returns an empty body field.
- `references/scope-narrowing.md` — Narrow or customize Google OAuth scopes when
  `setup.py`'s hardcoded scope list doesn't match what the user wants (e.g.
  `calendar.readonly` instead of `calendar`, or dropping Drive/Contacts).
- `references/eisenhower-matrix-google.md` — Set up Eisenhower Matrix 4-quadrant
  calendars (Calendar API) and task lists (Tasks API): create, color, classify,
  move events/tasks between quadrants.
- `references/google-calendar-colors.md` — Calendar vs event color palette
  reference: ID mappings, hex values, and the common pitfall of using the wrong
  palette.
- `references/gmail-label-colors.md` — Valid Gmail label background color
  palette (20 allowed hex values). The API rejects arbitrary hex colors.
- `references/gmail-filter-scope.md` — Filter creation requires
  `gmail.settings.basic` scope, which `gmail.modify` does not include.
  Workarounds: re-auth with settings scope, manual filter creation, or
  bulk-labeling via search instead.
- `references/gmail-bulk-labeling.md` — Pattern for applying labels to
  thousands of existing messages using Gmail search queries + batchModify, and
  flag-only bulk changes (mark inbox read/unread in one pass). 10-100x faster
  than iterating messages one-by-one. Includes the account-guard-before-batch rule.
- `references/gmail-exact-label-application.md` — Apply an approved label
  to an approved thread/master list without touching read/archive/delete
  state. Covers thread→message resolution (use `threads.get`, NOT the
  unreliable `q='threadId:…'` search which returns 0), the preflight →
  `modify(addLabelIds=…, removeLabelIds=[])` → read-back loop that proves
  UNREAD/INBOX unchanged, verify-labels-exist-first (never create a label),
  and the `--account` top-level flag order. Use for any narrow non-mutating
  label write.
- `references/k12-email-org-prompt.md` — Reusable prompt and workflow for
  setting up ADHD-friendly email organization for a K-12 IT admin. Covers
  inbox/archive scanning, label creation, bulk labeling, and filter setup.
- `references/read-only-gmail-labeling-proposal.md` — Discovery-ONLY inbox scan
  → labeling proposal (no mutation). Confirm identity via getProfile, enumerate
  exact label IDs + counts, metadata-only `in:inbox` scan, classify against a
  label system, output a proposal table + unclassified count, refresh the token
  in-memory (don't write back), and clean up scan files. Use BEFORE bulk-labeling.
- `references/conversational-task-lifecycle.md` — Natural-language task lifecycle: parse "also add X", apply reasonable defaults, absorb follow-up refinements, mark "I already did Y" tasks complete. Handles shorthand/typos, OOB message refinements, and duplicate prevention.
- `references/task-plus-calendar-scheduling.md` — Parallel task+calendar
  scheduling pattern: create a Google Tasks entry AND time-block on the
  appropriate quadrant calendar in one workflow. Post-reorg (Aug 2026) the
  task default is 🟡 Important + Not Urgent; cross-referencing, duration
  defaults, and pitfalls. Note: this reference's task-list examples still show
  legacy list names — resolve live IDs before writing.
- `references/system-level-google-api.md` — Working fallback pattern when
  the google-workspace venv is broken (python3.13/3.12 mismatch on
  hermeswebui systems). Covers system-level pip install, profile-level
  token paths, and full working code for any Google API.
- `references/bash-jwt-auth.md` — Bash-based JWT OAuth2 for Google service
  accounts using `curl`, `jq`, and `openssl`. No Python libraries needed.
  Covers JWT construction, RSA-SHA256 signing, token exchange, and caching.
  Use on servers where the google-workspace venv or `googleapiclient` isn't
  available.

## Gmail draft safety and verification

For authorized draft-only replies, create a Gmail draft with
`users.drafts.create`; never call `users.messages.send` or
`users.drafts.send`. Preserve mailbox state: do not delete, replace, label,
archive, or otherwise mutate an existing draft or the original message unless
the user explicitly authorizes that separate action. If a matching draft
already exists, leave it intact and create the requested new draft (or report
the existing one if the user asked only to verify it).

Always verify the mutation with a subsequent `users.drafts.get` read-back using
`format="full"`. Confirm the returned draft ID, nested message ID, thread ID,
`DRAFT` label, recipient, subject, `In-Reply-To`/`References`, and decoded
`text/plain` body. Normalize CRLF to LF only for comparison. The creation result
and read-back are the evidence; explicitly report that no send operation was
performed. For replies, preserve the supplied thread ID and original subject
with the normal `Re: ` prefix, and set threading headers from the target
message's actual `Message-ID`.

`drafts.get()` does not accept a `metadataHeaders` keyword in the Python client;
fetch the full payload and parse headers locally. See
`references/gmail-draft-workflow.md` for the detailed MIME pattern and
`references/gmail-draft-safety.md` for the read-only-preservation checklist.

## Gmail watcher + auto-draft cron pipeline

For automated inbox monitoring with agent-based drafting, see `references/gmail-watcher-draft-automation.md`. Covers: detection script (state file, skip-list, double-fire), draft script (threaded drafts, read-back), cron job setup (script param, enabled_toolsets, deliver), and work token path workaround.

## Conversational task creation and refinement

Treat short, typo-filled follow-ups as task intents when the action and timing are clear. Normalize only enough to make the task actionable while preserving the user's terminology in the title or notes. Examples: “also today test IT app for cadet account” means create one task titled **Test IT app for cadet account**, due today; “the monitor is due today” means update the already-created monitoring task's due date instead of creating a second task.

### Liam's Google Tasks defaults

**"Remind me to X" / "add a reminder" ALWAYS means a Google Task in Liam's PERSONAL account** (`google_token_personal.json`). This is his explicit default for any reminder phrasing — not a calendar event, not a cron job, not a one-shot alert. Use the personal token directly.

**Structure changed → 4-quadrant Eisenhower (Aug 2026).** Liam reorganized his personal Tasks from the old 5-list setup (`My Tasks`, `🔴 Do First`, `🟡 Delegate`, `🟢 Schedule`, `⬜ Eliminate`) into exactly four quadrant lists; the old lists were DELETED:
   1. 🔴 Important + Urgent
   2. 🟡 Important + Not Urgent
   3. 🔵 Urgent + Not Important
   4. ⚪ Not Important + Not Urgent

The old 🟢 Schedule / My Tasks default guidance below is now **legacy** — writing to those names errors (list deleted). Before creating a task, enumerate `tasklists()` live to find the current list IDs; default new work/deployment/reminder items to **🟡 Important + Not Urgent**. `My Tasks` still exists only as an inert, undeletable empty shell (see `references/google-tasks-bulk-reorganization.md`).

When Liam authorizes a work-task creation without naming a list, enumerate task lists and prefer the current default **🟡 Important + Not Urgent** list. Search that list for an active equivalent before writing; update the existing task rather than duplicate it. For an explicit “today” request, resolve the live calendar date and store it as a Google Tasks ISO-8601 due timestamp. Keep durable operational context (for example, the target system or identity domain) in `notes` as well as preserving it in a clear title.

For every task creation or refinement:
1. Resolve relative dates from the live current date; state the resolved date in the result.
2. Before creating, search the target list for an active equivalent task. If found, refine/update it rather than duplicate it.
3. For a user correction that changes timing, use the known list ID and task ID when available, preserve `title`, `notes`, `status`, `parent`, and `position`, and mutate only `due`.
4. Do not invent a deadline when the user did not give one. Do not create calendar events, recurring tasks, emails, or unrelated task changes.
5. When Liam gives a same-day **time-of-day deadline** (for example, “done by 3 PM today”), create the Google Task with that calendar date and repeat the exact time and timezone in `notes`. Google Tasks due dates are date-oriented, so do not claim the API will alert at that precise time. Create a separate one-shot reminder only when Liam asks to be reminded, or clearly authorizes it.
6. Always direct-read the final task record and report its ID, list, title, status, and due-date state.
7. **Batch “same thing …” follow-ups** — When Liam follows a task creation with “same thing for X” (or “and another for Y”), treat it as a sibling task with the SAME resolved due date as the one just created — do not re-derive the date or invent a new one. Confirm the shared due date in the summary.
8. **Speech-to-text artifacts** — Liam often dictates task titles, so “strings”, “powerstrip”, “gough”, etc. may be garbled or ambiguous. Preserve his literal phrasing in the title (he prefers decisive, un-asked action), and in the reply flag the likely typo and offer the corrected wording for one-keystroke confirmation. Do not silently rename the task to a guessed meaning.

### List selection (batch) vs default

**Post-reorg (Aug 2026):** the old 🟢 Schedule / My Tasks default lists no longer exist. Default new work/deployment/reminder tasks to **🟡 Important + Not Urgent**; for a rapid batch of same-day ("add X … same thing for Y") tasks, keep them consistent within one quadrant list so the batch stays together. Always resolve the current list ID from a live `tasklists()` call rather than assuming a name; 'My Tasks' (undeletable shell) is not a valid write target. If Liam later names a list, move tasks via `tasks().move(tasklist=src, task=id, destinationTasklist=tgt)`.

## Completion Verification

For conversational task completions, treat the operation as successful only after a read-back confirms each requested task's exact ID, title, and `status: "completed"`. Report the verified task IDs and leave similarly named or ambiguous tasks untouched. This is especially important when the user uses shorthand, typos, or a slightly different name than the stored task.

**No exact match → abort and confirm, never guess a near-match.** An exact `needsAction` title match is the only auto-completable case. If the user's referenced title doesn't exactly match any stored task but a reworded near-match exists (e.g. "NOMMA-IT-APP blank-screen bug" vs stored "Fix NOMMA-IT-APP bug: blank screen on new device assignment for cadet"), do **not** complete it on inference — the wording difference might be a distinct bug, a stale task, or a duplicate. Abort with no mutation, report the near-match with its task ID and status, and get explicit user confirmation before touching it. Note this is different from ticket **parenthetical metadata** (e.g. "Printer (Teri Keller)"), where the stored title is just the short base and confident matching is correct — see `references/targeted-task-completion.md`. Enforce the exact-match-only rule mechanically: a guarded script that skips the write unless there is exactly one exact `needsAction` match.

### Task-title corrections with potentially stale notes

When a user asks to correct a task title that contains a quantity, amount, date, or other material detail, inspect the existing `notes` during the exact-match pre-read. If the notes repeat the superseded detail, do **not** silently change them unless the user explicitly asked to update the notes too. Preserve all non-authorized fields, complete the title-only update, and clearly report that the note remains stale and offer a separate, explicit note update. This avoids accidentally broadening the requested mutation while ensuring the user knows about a conflicting reminder.

### Completing multiple tasks after an inventory

When Liam reports several completed items in one short, typo-filled message immediately after receiving a task inventory, interpret each clause as a completion request. Use that just-returned live inventory as candidate context, but still re-enumerate the target lists with active, completed, and hidden records included before writing. Resolve each clause to exactly one title-and-list pair; do not complete a task merely because one keyword overlaps. Update only the matched records, preserving all fields except `status`, then direct-read every record and report the completed titles and IDs together.

For targeted completion requests, enumerate all task lists and incomplete tasks with completed/hidden records included, then match by exact title plus the user-specified due date. Duplicate titles are common; never select by title or visual list position alone. Record the selected list ID, task ID, title, due date, and pre-update status before mutation. Update only those records with `tasks().update(tasklist=list_id, task=task_id, body=...)`, including the task `id` in the body. Preserve title, notes, due date, parent, and position, changing only `status` to `completed`. A body that omits `id` can produce `400 Missing task ID`; retry with the ID and preserved fields rather than broadening the mutation. Read each record back and include raw update/read-back API evidence. For Tasks-only requests, do not modify calendar items.

- `references/targeted-task-completion.md` — duplicate-title matching and update failure/recovery recipe.
- `references/surgical-task-deletion.md` — Delete a curated set of approved tasks
  from a list and leave the rest untouched: full-pagination scan, exact-title
  matching, delete by resolved ID, before/after verification. Covers the
  `tasks.list` `maxResults` 100-cap pagination gotcha.

## Pitfalls

- **`tasks.list` silently truncates at 100 results** — `maxResults` is capped
  at 100; passing `1000` returns only the first 100 tasks with no error. For
  anything that must see every task (inventory, duplicate detection, approved
  deletion), paginate on `nextPageToken` with `showCompleted=True,
  showHidden=True`. See `references/surgical-task-deletion.md`.
- **`tasks().update()` is a full PUT replace — omitted fields get WIPED** —
  `tasks().update()` replaces the ENTIRE task resource, not just the fields you
  send. Sending a sparse body like `{"id": ..., "status": "completed"}` **clears
  the title, notes, due, parent, and position to empty** (seen live: title wiped
  to `""` on a completion). For a single-field change (mark completed, adjust
  `due`), prefer **`tasks().patch()`** (true partial update) instead. If you must
  use `update()`, send the full preserved body: `id`, `title`, `notes`, `due`,
  `status`, `parent`, `position`. If a field was already wiped, re-fetch the task
  and restore the missing fields while keeping the intended change, then re-read
  to verify. Treat `update()` with a sparse body as a bug — prefer `patch()`.
- **Cross-profile token path mismatch** — The google-workspace skill's
  google_api.py script resolves the token path relative to the running
  profile's HERMES_HOME (e.g. ~/.hermes/profiles/<profile>/), NOT the global
  ~/.hermes/. The token lives at the global level. Fix: copy tokens into the
  profile directory, or use the direct-Python approach with an absolute path
  above. The `google_token_{account}.json` naming convention works identically
  in both locations.
- **Token filename mismatch across profiles** — When pointing HERMES_HOME at
  another profile (e.g. office-productivity), the token file may be named
  `google_token_personal.json` while the script expects `google_token.json`.
  Fix: create a symlink — `ln -sf google_token_personal.json google_token.json`
  inside the target profile directory.
- **Scopes must come from the SAME token file being loaded** —
  `Credentials.from_authorized_user_file(TOKEN, scopes)` refreshes with the
  scope list you pass, so pulling scopes from a profile helper that reads a
  DIFFERENT token file (e.g. `google_api._stored_token_scopes()` resolved
  against the wrong HERMES_HOME) fails the refresh with `invalid_scope` even
  though the token file itself is valid. Load scopes from the token JSON you
  are actually using: `json.load(open(TOKEN)).get("scopes", [])` — see the
  credential-loading snippet above, which already does this.
- **Multi-account tokens** — Each account gets its own file: `google_token_personal.json`, `google_token_work.json`. When adding a second account, use the `google-multi-account` skill's standalone script (see its `templates/reauth_custom_scopes.py`). **`setup.py` does NOT support `--account`** — it always writes to `google_token.json`.
- **All-day → timed event migration** — You cannot patch an all-day event (date-only start) into a timed event (dateTime start) — the API rejects it with `HttpError 400: Invalid start time.`. You must delete the old all-day event and insert a new timed event.
- **`~` expansion** — Inside a Hermes profile sandbox, os.path.expanduser("~")
  resolves to the profile's home dir, not the real user home. Always use the
  absolute path `/home/liam/.hermes/` or compute it from `$HOME`.
- **Token expiry handling** — The token auto-refreshes if `refresh_token` is
  present. Save the refreshed token back to disk immediately after refreshing
  so subsequent calls don't hit expiry.
- **Scope verification** — Before calling an API, verify the required scope is
  in the stored token. Read `token_data["scopes"]` and compare against the
  API's required scopes. If missing, re-run the google-workspace setup with
  the additional scope and `--revoke` first.
- **Venv selection** — Use the venv at
  `/home/liam/.hermes/venvs/google-workspace/bin/python3` to run scripts.
  **This venv has dead python3 symlinks on this LXC.** Prefer `/app/venv/bin/python`
  (Python 3.14, googleapiclient pre-installed) for one-off scripts, or install at
  system level via `pip3 install google-api-python-client`.
- **Broken venv on hermeswebui systems** — On systems running as
  `hermeswebui` (not `liam`), the google-workspace venv at
  `/home/hermeswebui/.hermes/venvs/google-workspace/` may have python3.13
  site-packages but a python3 symlink to the system's python3.12, creating
  a broken import chain. **Fix**: install at system level and use system
  python3 directly:
  ```
  pip3 install google-api-python-client google-auth-httplib2 google-auth-oauthlib
  python3 -c "from googleapiclient.discovery import build; print('ok')"
  ```
  Then use the system `python3` binary instead of the venv one. Token path
  is at `/home/hermeswebui/.hermes/profiles/<profile>/google_token_personal.json`
  (profile-level, not global). See `references/system-level-google-api.md`.
- **MCP server token goes stale** — The google-personal MCP server at
  `/home/liam/.hermes/google-personal/` stores its own `token.json` that can
  expire with invalid_grant even when the master token at
  `~/.hermes/google_token_personal.json` is still refreshable. Recovery:
  refresh the master token using the google-personal venv, then copy the
  refreshed token to the server's token.json. See `references/token-recovery.md`.
- **`google_api.py --account` is a TOP-LEVEL flag (before the subcommand)** —
  Place `--account work|personal` on the main parser, e.g.
  `python google_api.py --account work gmail labels`. Putting it after the
  subcommand (`gmail labels --account work`) fails with
  `unrecognized arguments: --account work`. The default is `personal`, so
  always pass `--account work` explicitly when targeting the work account to
  avoid accidentally operating on the personal token. See
  `references/gmail-exact-label-application.md`.
- **`google_api.py does not support Tasks`** — The google-workspace skill's
  `google_api.py` only supports: gmail, calendar, drive, contacts, sheets,
  docs. For Google Tasks, People, Classroom, or any other API, use the direct
  Python approach (build the service directly with googleapiclient).
  Attempting `google_api.py tasks list` fails with `invalid choice: 'tasks'`.
- **Gmail filter creation needs gmail.settings.basic** — The `gmail.modify`
  scope does NOT include `/auth/gmail.settings.basic`. Calling
  `settings().filters().create()` returns 403. Workaround: re-auth with the
  settings scope, or use `gmail-bulk-labeling.md` pattern on existing messages
  and give the user manual filter rules for future mail.
- **Gmail label colors use a strict 20-color palette** — Arbitrary hex values
  are rejected. See `references/gmail-label-colors.md` for the full palette.
  Use the discovery snippet in that reference if testing new values.
- **Gmail message IDs are account-scoped** — A message ID that returns 404
  under the default account may exist under another configured account. Search
  with each explicitly selected account before reporting it missing.
- **CLI message reads may omit MIME details** — `google_api.py gmail get` can
  return an empty body and does not expose the full MIME tree or attachment
  IDs. For inline image inspection, fetch the message with Gmail API
  `format="full"`, recursively walk `payload.parts`, match the filename/MIME
  type/Content-ID, retrieve the attachment bytes through
  `users.messages.attachments.get`, and verify the decoded byte count before
  vision inspection. Keep this workflow read-only and remove temporary files.
  See `references/gmail-inline-attachment-inspection.md` for the evidence
  checklist and a reusable direct-client pattern.