# Google Calendar — Editing an Event After Create (Post-Create Field Addition)

Scenario: you create a calendar event via the CLI or direct client, then later
realize it needs an extra field (e.g. a `description` added after creation,
or the location was wrong).

## The core fact: `google_api.py` has NO calendar update/patch subcommand

The google-workspace CLI wrapper's `calendar` parser only exposes
`list`, `create`, and `delete`. There is NO `calendar update` / `calendar patch`.

So a field you omit at create time (e.g. `description`) cannot be attached
later via the CLI. You must go direct with the Python client.

The next step you might reach for is `events().update()` — but like Tasks,
`events().update()` is a full PUT **replace** that WIPES any omitted field
(summary, location, start, end...). For a single-field addition use
**`events().patch()`**, which is a true partial update and leaves untouched
fields intact.

## Working flow (proven live)

1. Create with the CLI, capture the returned `id`:
   ```bash
   $GAPI --account <a> calendar create \
     --summary "Senior Parent Night" \
     --start 2026-08-26T17:30:00-05:00 \
     --end   2026-08-26T19:30:00-05:00 \
     --location "NOMMA Gym"
   # -> {"status":"created","id":"8d3nnavl7aj0h38haf2v55r4i8","summary":...,"htmlLink":...}
   ```
   (`--account` is a TOP-LEVEL flag and must precede the subcommand.)

2. Attach the missing field with `events().patch()` using the direct client
   (load the token exactly as in the SKILL.md credential pattern):
   ```python
   from google.oauth2.credentials import Credentials
   from google.auth.transport.requests import Request
   from googleapiclient.discovery import build

   tok = "/home/liam/.hermes/profiles/orchestrator/google_token_personal.json"
   creds = Credentials.from_authorized_user_file(
       tok, scopes=["https://www.googleapis.com/auth/calendar"])
   if creds.expired and creds.refresh_token:
       creds.refresh(Request())
       with open(tok, "w") as f:  # persist refresh so later calls don't expire
           f.write(creds.to_json())

   svc = build("calendar", "v3", credentials=creds)
   r = svc.events().patch(
       calendarId="primary",
       eventId="8d3nnavl7h0h38haf2v55r4i8",
       body={"description": "Held in the gym this year. Update the Google Slideshow as needed."},
   ).execute()
   ```

3. Verify by re-reading the returned patch response (or `events().get(...)`):
   confirm `summary`, `start`, `end`, `location`, and the new `description`
   are all present and correct.

## Pitfalls

- `events().update()` wipes omitted fields — prefer `patch()` for single-field
  edits.
- You cannot patch an all-day (date-only) event into a timed (dateTime) event —
  `HttpError 400: Invalid start time.`; delete + re-insert instead.
- Use an absolute token path; `~` expands to the profile dir inside a profile
  sandbox.