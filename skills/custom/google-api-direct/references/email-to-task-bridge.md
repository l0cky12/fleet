# Idempotent Email → Google Tasks Bridge (cron-safe)

Pattern for a script that periodically scans a Gmail inbox for NEW help-desk /
action emails and turns each into ONE Google Task, deduped so re-runs never
duplicate. Proven build: `ticket_to_task.py` (cron every 30 min).

## Core safety/invariants
- **Two-token split**: READ work Gmail with the work token; WRITE Tasks only
  with the personal token (which carries `https://www.googleapis.com/auth/tasks`).
  A single script can load both token files independently — they're just JSON
  files loaded via `Credentials.from_authorized_user_info`.
- **Never mutate the source mailbox** (no send/move/label/delete). The ONLY
  non-local write is Tasks creation in the target account, plus the state file.
- **Idempotent by design** — a given source identity ever yields at most one task.

## Dedup that survives transient API failures
Naive "remember threadId in state, create task, then mark done" can double-create
if the process crashes between the insert and the state save. Guard twice:
1. **State-file dedup** by Gmail `thread_id` (not message id) — a whole thread
   becomes one task. Only add the thread to the processed set AFTER a
   successful non-dry-run insert.
2. **Re-check before insert**: enumerate the target task list
   (`showCompleted=True, showHidden=True`) and skip if any existing task's
   `notes` already contains the threadId. Store `Gmail threadId: <id>` in
   `notes` precisely for this lookup. This makes a re-run orphan-proof.

## Gmail "since last run" precision
- Gmail `q` supports only day-granular `after:YYYY/MM/DD`. For millisecond
  precision, fetch `messages.list` with a broad query (e.g. `in:inbox
  after:<date>` capped ~50) then filter in code: skip any message whose
  `internalDate` < stored `since_ms`. Persist `since_ms` in the state file.
- `newer_than:2d` is too coarse for a 30-min cadence; prefer a wide window
  + code-level `internalDate` filtering.

## Ticket heuristic (false positives acceptable, false negatives worse)
Skip clearly-automated mail; keep everything else as a candidate:
- Drop if `From` contains: noreply / no-reply / donotreply / newsletter /
  marketing / alerts@ / notifications / automated / mailer / bounce / postmaster.
- Drop if a list header is present (`List-Id`, `List-Unsubscribe`, `List-Help`).
- Drop obvious bulk markers in Subject (`[unsubscribe]`, `newsletter`, ...).
This WILL let real noise through (OTP codes, security notices, e-signature
reminders) — that's the accepted tradeoff. If unwanted noise matters, add
suspicious-sender / OTP / e-signature detection as a refinement, don't weaken
the heuristic so far that real tickets get missed.

## Task write pattern (personal account)
- Find target list: prefer `isDefault: true`, else titles `"My Tasks"` /
  `"🟢 Schedule"`, else first — no Google account sets `isDefault` reliably.
- `notes` field carries the working detail (this is the user's hard convention
  — ALWAYS put detail in `notes`, not just the title): sender + snippet +
  `Gmail threadId` + an "auto-created" marker.
- `due` is date-oriented: next-day = `(today UTC-relations) + 1d` in the user's
  tz, formatted `YYYY-MM-DDT00:00:00.000Z` (full ISO `Z` form required by Tasks
  API — bare `YYYY-MM-DD` is rejected).

## CLI shape for cron
`--dry-run` (print would-create, write nothing), `--backfill` (first-run
processes backlog instead of new-tickets-only), `--skip-workday` (defer gate to
`check_workday.py`). Default Option A: first run seeds `since`=now and creates
NOTHING from existing backlog; only future tickets convert. Silent (exit 0, no
stdout) when nothing new — that's the watchdog contract.
