---
name: personal-calendar-operations
description: "Use for safe personal calendar changes."
version: 1.1.0
author: Hermes Orchestrator
license: MIT
metadata:
  hermes:
    tags: [Google, Calendar, personal, approvals, verification]
    related_skills: [google-workspace, google-multi-account]
---

# Personal Calendar Operations

Use when a user asks to list, create, reschedule, or delete events in their **personal** calendar. This skill governs safe account selection, intent disambiguation, mutation approvals, and evidence-backed verification.

## Principles

- Treat calendar writes and deletions as state-changing actions.
- Use the personal account only when the user specifies personal. Never infer that a work calendar is in scope.
- Separate discovery from mutation whenever matching is ambiguous or multiple candidate events exist.
- Do not expose OAuth tokens, client secrets, callback URLs, or event descriptions unnecessarily.
- **Route to the right backend before reading or writing anything.** "Check my calendar" and "Put this on my calendar" are both ambiguous — the phone has iCloud, multiple Google accounts, and possibly Exchange. Decide which service to use before touching an API.

## Workflow

1. **Establish scope.** Identify account (`personal` vs `work`), timezone, operation, intended event title, and date range. Use the user's configured local timezone unless they specify another.

2. **Choose the backend.** Before any calendar operation (read or write), clarify which calendar service the user means:
   - If the user says nothing specific, **ask** — iCloud, personal Google, or work Google. Do not default to Conduit's phone calendar.
   - If the user says **Google Calendar** → use the **Google Calendar API directly** (google-api-direct skill, personal token). Do NOT route through Conduit calendar tool — Conduit routes through the phone's sync, which can push to the wrong account (iCloud instead of Google), timezone-shift events, and stores only a bounded set of recent events (~23, titles/times/places only, no notes/attendees/links). For Google Calendar reads, Conduit will almost certainly return an incomplete picture.
   - If the user says **iCloud** → use Conduit calendar tool.
   - When using Conduit for an event whose date is in a different DST period than "now" (e.g. we are in CDT -05:00 but the event is after DST ends in CST -06:00), pass the **explicit offset for the target date**, not the current offset. Verify the event time via `conduit_calendar events` query right after creation.
   - If the user says "my calendar" or similar and there is no prior pattern, ask rather than assuming. The saved cost of one question beats the cost of creating in the wrong place.

3. **Read-only discovery.** Confirm the authenticated account identity and list a tightly bounded time interval. Collect candidate event IDs, summaries, and start/end times.

4. **Disambiguate.** If wording such as “at 11” could refer to an event start time or an event overlapping that time, present the matching candidates and ask the user to select an exact set. Do not guess.

5. **Approval gate.** Before create, update, or delete, state the exact account, event IDs (or event fields), and resulting action. Obtain explicit approval for that exact mapping.

6. **Apply only the approved mutation.** Use the selected backend:
   - Google API: pass the account selector before the API subcommand, e.g. `--account personal`. Do not batch unrelated events.
   - Conduit: the conduit_calendar tool routes through the phone. Use only when the user explicitly wants iCloud or you have confirmed the target calendar exists on a known Google API account.

7. **Read-back verify.** Re-list the same bounded window and verify the intended state by event ID. For deletion, prove the approved IDs are absent; for create/update, prove the intended fields match.

8. **Report concisely.** State what changed, account used, verification result, and any limits in audit evidence. Do not claim exclusivity over unrelated events unless an actual before/after record proves it.

## Deletion Checklist

- [ ] Personal account confirmed
- [ ] Date range and timezone bounded
- [ ] Candidate IDs and times shown to user
- [ ] Exact deletion set explicitly approved
- [ ] Only approved IDs deleted
- [ ] Post-delete readback shows every approved ID absent

## Pitfalls

- **events().list rejects naive timeMin/timeMax.** Passing `2026-09-01T00:00:00` (no offset) returns `400 Bad Request` with no useful detail. Build timezone-aware datetimes (`datetime.fromisoformat(day).replace(tzinfo=ZoneInfo("America/Chicago"))`) and pass `dt.isoformat()` so the offset is included. Naive strings only work for some accounts/scopes and fail unpredictably — never rely on them.
- **Token scope vs account identity are two different checks.** A token having the `calendar` scope does not mean it is the account the user means. On this machine (verified 2026-09-01): `~/.hermes/google_token_personal.json` is Liam's account but has ONLY the `tasks` scope (403 on any Calendar call); `~/.hermes/google_token.json` AND `~/.hermes/google-personal/token.json` have full Calendar scope but belong to the dedicated agent account (vernondustin047@gmail.com). **The orchestrator profile's own `profiles/orchestrator/google_token_personal.json` also has calendar scope and also belongs to the agent account** — confirmed 2026-09-16 when a calendar write to it landed on vernondustin047@gmail.com. Per the 8/30 profile design, "personal Google" means that agent account. Before writing, verify BOTH: scopes in the token file, and account identity via `calendars().get(calendarId='primary')` → the account email is in the response. Never silently write events to a different account than the user expects — list the options and ask.
- **When the user says "on my personal account" after being shown an account-mismatch blocker, that IS the approval — write to the account you offered.** 2026-09-01: Liam was told his only Calendar-capable token was the agent account, chose "on my personal account", and the three Carver events were correctly written there with a plain disclosure of which account "personal" resolved to. Don't re-ask after that choice; just label the account in the report.
- **Time phrasing can be ambiguous.** “Friday at 11 AM” may describe an 11:00 start or a 10:00 event that spans 11:00. Enumerate candidates rather than selecting by title alone.
- **IDs are the mutation boundary.** A matching title is insufficient evidence for deletion; use explicitly approved IDs.
- **Account flags are positional.** With the Google wrapper, put `--account personal` before the service/subcommand so the correct credential is selected.
- **Scratch helpers belong in the venv dir, not ~/.hermes root or profiles.** Writes under `~/.hermes/profiles/<name>/` are blocked by the protected-agent guard for headless flows. Verified-safe scratch location: `/home/liam/.hermes/venvs/<name>_tmp.py`. Interpreter: USE `/app/venv/bin/python` (pre-installed googleapiclient, Python 3.14) — the per-profile venvs at `/home/liam/.hermes/venvs/*/bin/python` have dead python3 symlinks on this LXC. Clean up with `rm`. Keep idempotency checks (bounded `events().list` for an exact-title match) before inserts so a re-run never duplicates events.
- **Readback is not a complete audit log.** A later current-state listing verifies the target events' state but cannot alone prove that no unrelated event changed in the past.
- **Token refresh is not an event mutation.** If a normal authenticated read refreshes a token, disclose only when relevant; never treat it as a calendar-content change.
- **Conduit DST cross-boundary shift.** When Conduit receives an event time specified with the current DST offset but the event date falls in the other DST period (CDT→CST on Nov 1), the phone may apply the target date's offset instead of the one you sent, shifting the displayed time by an hour. Always pass the **explicit offset for the target date**, not the current date's offset. Always verify the event time via conduit_calendar events query immediately after creation — a mismatch means the event is an hour off and must be updated.
- **Conduit phone sync stores only a bounded, limited view.** The iPhone shares at most ~23 recent events across all calendars, with only titles, times, and places — no notes, attendees, links, or descriptions. The sync window also lags behind the source (check the `as_of` timestamp in the response). For a complete or detail-rich picture of any calendar, use the source API directly (Google Calendar API, iCloud API) rather than relying on Conduit's cached view. This applies to reads as well as writes: Conduit is useful for quick checks of what the phone last saw, but its gaps mean you must verify with the source before acting on what looks like empty or incomplete results.
- **"Appointments" calendar identity is not known to my API tokens.** The "Appointments" calendar that Conduit shows as a Gmail-sourced calendar often belongs to a Google account that I do NOT have an API token for. Creating an event there via Conduit means I cannot verify, update, or manage it through the Calendar API — the event is invisible to direct API queries against any token I hold. Before creating a Google Calendar event via Conduit, check: does one of my API tokens (personal or work) have an "Appointments" calendar in its calendarList? If not, the event lands on an account I cannot manage. Prefer the direct Google Calendar API for any Google-targeted event so the write is auditable.
- **When the user says "I want it on Google Calendar" after an event was created elsewhere, do NOT re-write via Conduit.** Use the direct Google API with the known personal token to create the event. Conduit routes events through the phone's sync layer, which may push to iCloud instead of Google even when told "Google" — the phone's default calendar service may override the target. Direct API avoids this ambiguity.

## Reporting Template

```text
Outcome: <exact events created/updated/deleted>
Account: personal Google Calendar
Validation: <bounded readback and observed IDs/fields>
Assumptions: <timezone and any user-confirmed interpretation>
Open issues: <audit or ambiguity limits, if any>
```