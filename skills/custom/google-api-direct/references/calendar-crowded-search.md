# Calendar Event Discovery + Reschedule (crowded calendars)

Patterns for reliably finding and moving a single event on calendars that are
cluttered with recurring short blocks (e.g. hourly "📧 Check Email - Tickets").
Learned while rescheduling a "Tattoo" appointment and adding family dinners to
Liam's personal calendar.

## Why `calendar list` is unreliable here

The google-workspace CLI `calendar list` defaults to `maxResults=25` and returns
recurring instances as individual items. On a calendar with 8+ daily recurring
blocks (09:00-16:00 "Check Email - Tickets"), those instances fill the 25-result
cap and a one-off real event is silently dropped from the response — even when
you bound a tight date window. Symptom: you run `calendar list --start ... --end ...`
for a specific week, get back only recurring blocks, and the appointment you are
looking for simply is not there. Do NOT conclude it doesn't exist; it is hidden.

## Find a named event: direct API `q=` full-text search

Use `service.events().list(..., q="<keyword>")`. `q` matches against summary,
description, and location (case-insensitive).

```python
results = service.events().list(
    calendarId="primary",
    q="tattoo",
    timeMin="2026-07-01T00:00:00Z",
    timeMax="2026-10-01T00:00:00Z",
    maxResults=20, singleEvents=True, orderBy="startTime",
).execute()
for e in results.get("items", []):
    print(e["id"], e.get("summary"),
          e["start"].get("dateTime", e["start"].get("date")),
          "->", e["end"].get("dateTime", e["end"].get("date")))
```

- Try several `q` variants (e.g. `tattoo`, `tatt`, `Tattoo`) — a truncated or
  differently-spelled summary still matches a substring.
- Recurring "Tattoo" appointments may exist on multiple dates (e.g. monthly
  sessions). Pick the one whose start falls in the month the user means. Do not
  move all of them.
- Load the skill module + set `GOOGLE_ACCOUNT` for token selection, or use the
  credential block from the umbrella SKILL.md.

## Move a timed event to a new date (same time)

There is no CLI update; call `events().update()` directly with a body containing
only the new `start`/`end`. Other fields are preserved.

```python
body = {
    "start": {"dateTime": "2026-08-31T15:30:00-05:00", "timeZone": "America/Chicago"},
    "end":   {"dateTime": "2026-08-31T16:30:00-05:00", "timeZone": "America/Chicago"},
}
service.events().update(calendarId="primary", eventId=event_id, body=body).execute()
```

## Verification gotcha: `events().get()` / `update()` omits `summary`

A single-event `events().get()` (and the `update()` return) does NOT reliably
include a `summary` key. This raised `KeyError: 'summary'` in practice. Verify a
reschedule by re-`get()`-ing and reading `start` / `end` / `id` / `htmlLink`;
use `ev.get("summary", "")` rather than `ev["summary"]`.

## Creating the dinner-style events (timed)

```python
event = {
    "summary": "Dinner with Mom, Dad, Brooke & Alex",
    "start": {"dateTime": "2026-08-19T18:00:00-05:00", "timeZone": "America/Chicago"},
    "end":   {"dateTime": "2026-08-19T20:00:00-05:00", "timeZone": "America/Chicago"},
}
created = service.events().insert(calendarId="primary", body=event).execute()
# created.id and created.htmlLink are the durable references.
```

## Workflow notes

1. Resolve relative days from the live current date (e.g. "Wednesday night" =
   today's week's Wednesday) and confirm the date/time with the user before
   mutating, especially when a time was not given (default dinner 18:00-20:00
   and confirm).
2. Create events, then verify each with a fresh `calendar list` filtered to the
   created summaries (or direct `events().get`), not just trust the insert return.
3. When the user references an event by name to move it, find by `q=` search
   first, confirm the target date, then update and re-read.
