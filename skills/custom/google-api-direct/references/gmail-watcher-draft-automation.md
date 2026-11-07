# Gmail Watcher + Auto-Draft Cron Pipeline

Pattern: cron-triggered detection script → agent-based drafting with user style + unslop.

## Detection script (`it-inbox-watch.py`)
- Gmail query: `to:{address} newer_than:1d`
- Dedup by threadId via state file (processed set, prune >3 days)
- Skip-list (case-insensitive substring on from+subject+body → silent, no draft)
- Write pending queue + mark processed after entry (crash-safe order)
- Double-fire: check → sleep 30 → check (30s cadence inside 1-min cron)
- Time gate inside script for start-of-day precision (cron window is hour-level)
- `--dry-run` for safe testing; `--selftest` for offline logic validation

## Draft script (`it-inbox-draft.py`)
- `--thread-id <id> --body-file <path> [--subject <override>] [--dry-run]`
- Builds RFC2822 raw reply via `email.message.EmailMessage` with threading headers
- `users.drafts.create` with `threadId` set for threaded reply
- Read-back verify via `users.drafts.get(format="full")`: draft ID, label, recipient, subject, body
- On success: remove from pending + add to processed state
- NEVER send, label, move, or delete

## Cron job setup (`cronjob_manage`)
- `script:` — relative path under `~/.hermes/profiles/orchestrator/scripts/`; stdout injected into agent prompt
- Agent prompt: self-contained, inline style + unslop rules (cron agents may lack skills toolset)
- `enabled_toolsets: ["terminal", "file"]` — grants tools without config edit
- `deliver: "origin"` — notifications into creating chat
- `attach_to_session: true` — user can reply to notifications

## Token workaround
- `google_api.py` ignores `GOOGLE_TOKEN_WORK` env var (uses `$HERMES_HOME/google_token.json` instead)
- Fix: `HERMES_HOME` → dir where `google_token.json` symlinks to `google_token_work.json`
- Verify send-as address before creating drafts: `users().settings().sendAs().list(userId='me')`

See `gmail-draft-workflow.md` for MIME pattern details.

## Pitfalls

**Re-print pending items every tick.** The detection script skips
items already in `processed`. If items exist in `pending` that are
ALSO in `processed` (state restore, manual queue fixup, partial draft
failure), the script prints nothing → agent gets empty context →
silent tick with 0-byte output. Fix: the script must re-print items
still in `pending` regardless of whether they were already `processed`.
Better: keep `processed` as the set of *completed* work, not *detected*
work.

**State recovery after manual draft cleanup.** If the user clears
drafts from Gmail (web/app) while the pending queue still holds those
threads, the next tick will detect them as already-processed and skip
them — no new drafts created. Recovery: clear both `pending` and
`processed` entries for the affected threads, or delete the state files
entirely (the next tick re-enqueues everything from the Gmail query).

**`deliver: 'origin'` may route to a disabled platform.** On this host,
`origin` resolves to the first configured delivery channel (Matrix),
which may be disabled. The job runs fine but no notification appears
in the desktop chat. Fix: set `deliver: 'bot-chat'` for reliable
desktop notification.

**Token path mismatch with work account.** The detection script needs
`GOOGLE_TOKEN_WORK` but the google-api helper looks for
`google_token.json` under `$HERMES_HOME`. Workaround: point
`HERMES_HOME` to a directory where `google_token.json` is a symlink to
`google_token_work.json`. Verify with a dry-run before deploying.