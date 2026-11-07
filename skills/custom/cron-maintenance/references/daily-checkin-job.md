# Daily Morning Check-in — job structure & completed-task handling

Job id `b9935f361d99`, name "Daily Morning Check-in", schedule `15 6 * * *` (6:15 AM America/Chicago),
agent-based, delivered to Bot Chat (`deliver: bot-chat`, attach_to_session: true) — shows in the Hermes WebUI. Switched 2026-09-25 from Matrix room `!JETLRueDnWrqNlDTak:didyoushitmypants.com` (Matrix disconnected 2026-09-24 → `blocked_config` silent skips). It is Liam's "morning brief".

## What the job does each run
1. **Workday check** — runs `~/.hermes/profiles/orchestrator/scripts/check_workday.py`. If not a NOMMA workday, it stops with an "Enjoy your day off" note.
2. **Email** — read-only pull of last-24h mail from work account `ldecareaux@nomma.net` (work Gmail token), grouped Action/Vendor/Admin. Never re-labels without approval.
3. **Tasks** — read-only pull of PERSONAL Google Tasks (token `google_token_personal.json`), 4 Eisenhower lists: 🔴 Important + Urgent, 🟡 Important + Not Urgent, 🔵 Urgent + Not Important, ⚪ Not Important + Not Urgent.
4. **Alerts** — optional digest from `cron/output/`; skipped silently if none.
5. **Priorities + time-block** — proposes today's top-3 and creates **45-min CALENDAR EVENTS on the personal calendar** (description "Morning check-in time block"). Work calendar is read-only — never touched.
6. **Deep research** — Hermes community (GitHub issues/discussions/docs) → 3 improvements for Liam, 3 setup tips, plus cybersec/AI/sysadmin news.
7. **Weather** — Gretna, LA (70053), high/low + a heads-up line.

Full session transcripts are stored under `@session:orchestrator/cron_<jobid>_<runstamp>` (searchable via session_search).

## Verified Google Tasks write pattern (used for completing/moving briefed items)
- Token: `~/.hermes/google_token_personal.json` — has the `tasks` scope (Tasks writes verified working 2026-09-01). NOT the work token.
- ⚠️ **Account identity UNVERIFIED — check before asserting.** This file previously
  claimed the personal Tasks token was `vernondustin047@gmail.com`, but 2026-09-01
  discovery showed the tokens' identities do NOT line up with their filenames:
  `google_token.json` and `~/.hermes/google-personal/token.json` both carry full
  Calendar scope and belong to `vernondustin047@gmail.com` (the dedicated agent
  account), while `google_token_personal.json` has ONLY the `tasks` scope. Tasks
  operations work on it regardless — but if a task requires naming the Tasks account
  owner (e.g. "which calendar pairs with these tasks"), verify identity first via an
  API call (e.g. OAuth userinfo or a calendar `calendars().get('primary')` on a token
  that has the scope) rather than trusting the filename or older session notes.
- `tasks().update()/patch()` is a PUT that REPLACES the whole task — always `tasks().get()` the full task first, rebuild the body preserving `title`/`notes`/`due`, then update. Never send a body missing `title`.
- **Move** between lists = `tasks().move()` (not update). **Complete** = update body with `status="completed"` (title preserved).
- Match by EXACT title inside the correct list before any write; cross-check task id when known.
- **When the user says they "did" a briefed priority, first determine whether an open matching Task exists.** The top-3 priorities are calendar events, not Task items — e.g. "Action1 quote → Dane signs" existed only as a 9:00 AM calendar block and had no matching open Task (all Action1 Tasks were already completed). No match/multiple candidates → report and ask; do not fabricate a completion.
