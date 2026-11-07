---
name: it-inbox-watcher
description: Use when the it-inbox watcher cron needs debugging or edits.
---

# IT inbox watcher + auto-draft

Cron `235a64113756` runs every minute 06:30-15:30 weekdays (agent-mode). Flow: `it-inbox-watch.py` (stdout lists new actionable mail) -> tick agent fetches thread, writes reply body, runs `it-inbox-draft.py --thread-id --body-file`. Draft-only, never send.

## Ad-hoc inbox sweep (not the cron)

"Look at my work inbox and tell me what's going on with <topic>" is a read-only sweep, not a watcher tick. Order:

1. Enumerate ids once with a sender/subject query (`from:italert@nomma.net`, `subject:...`) and save them to scratch JSON. A bare keyword query over-matches: `wazuh` also returns a pentest report and a vzdump notice, so filter by sender for alert mail.
2. Pull metadata (Subject/Date/From) for a SAMPLE, not all ids: newest 25, plus a few at the middle and the oldest, which dates the backlog.
3. Fetch `format="full"` bodies for 3-4 emails only, one per alert family. The body carries the raw event fields that decide the verdict; the subject line alone does not.
4. Quantify from subject prefixes (alert family counts, host counts, per-day counts) rather than reading every mail. For `[Wazuh L<n>]` alert subjects, parse all three in one pass: level from `L<digits>]`, family from the text between the prefix and ` on `, host after `on `; group counts by family+host from subjects alone, then fetch one body per family for the event-level evidence.
5. Route the analysis to the owning specialist profile as a kanban task carrying the counted evidence and the sampled bodies. Do not write the domain verdict in the orchestrator, even when the answer looks obvious from the samples.

Rate limiting and quota behavior for these calls: see `references/work-gmail-api.md`.

## Layout

- Canonical scripts: `/home/liam/.hermes/profiles/orchestrator/scripts/it-inbox-{watch,draft}.py`
- Cron looks up the WATCH script only in `/home/liam/.hermes/scripts/` — after editing the canonical watch script, copy it there. The cron prompt invokes the draft script by absolute orchestrator path.
- State: `orchestrator/scripts/state/it_inbox_watch_state.json` (processed, 3-day TTL) + `it_inbox_pending.json` (queue).
- Work Gmail token: `orchestrator/google_token_work.json` — supports `gmail.modify` scope (read, write, label, batchModify) but NOT `gmail.settings` (cannot create filters). See `references/work-gmail-api.md` for auth pattern and batch-label workflow.
- Thread fetch helper: `HERMES_HOME=/home/liam/.hermes/profiles/orchestrator/scripts/gmail-work-home python3 .../google_api.py gmail get <messageId>`.

## Gotchas

- `gmail get` takes a MESSAGE id, not a threadId. For thread content use the Gmail API directly: `users().threads().get()`.
- Stranded pending entries (tick died between watch and draft) are invisible to the watcher because dedup keys on processed. Watch script re-prints pending entries older than 15 min each tick (`stale_pending()`), so the next tick retries the draft. If a thread is marked processed but never drafted and missing from pending, re-add its entry to `it_inbox_pending.json` manually, then run the draft script.
- Verify a draft exists for a thread by listing drafts and matching `threadId` (google_api.py has no drafts action; use the API directly).
- Reply style: "Ms./Mr. LastName", close exactly `From,\nLiam Decareaux`, no em dashes, no chatbot phrases, never invent ticket numbers/dates. Phish checks: ask sender to forward the original as attachment; never confirm unseen mail.
- Gateway updates/restarts bounce ticks with GatewayUnavailableError (starting/draining) — transient, self-heals on next tick. Do not restart the gateway mid-update.
- Both scripts ship `--selftest`; run it after any edit.
