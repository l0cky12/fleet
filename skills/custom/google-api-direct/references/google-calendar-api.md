# Google Calendar API — Common Patterns

All examples assume `service = build("calendar", "v3", credentials=creds)` with the credential-loading pattern from the SKILL.md.

## All-Day Events

Use `"date"` (no time) for the start and end — not `"dateTime"`. The end date is the day AFTER the last day of the event.

```python
# Single-day all-day event (Oct 5):
event = {
    "summary": "Concert",
    "start": {"date": "2026-10-05", "timeZone": "America/Chicago"},
    "end":   {"date": "2026-10-06", "timeZone": "America/Chicago"},
}
```

```python
# Multi-day all-day event (Sep 18 through Sep 20):
event = {
    "summary": "Riot Fest 2026",
    "location": "Chicago, IL",
    "start": {"date": "2026-09-18", "timeZone": "America/Chicago"},
    "end":   {"date": "2026-09-21", "timeZone": "America/Chicago"},
}
# End date = Sep 21 because Google APIs use exclusive end dates.
# The event shows as Sep 18–20.
```

## Recurring All-Day Events

For repeating reminders, expirations, or subscriptions (monthly, yearly, etc.). Use `date`-based start/end with a `recurrence` RRULE.

```python
# Monthly on the 1st, Feb 1 through Apr 1, 2027:
event = {
    "summary": "Car insurance reminder",
    "start": {"date": "2027-02-01"},
    "end":   {"date": "2027-02-02"},
    "recurrence": ["RRULE:FREQ=MONTHLY;BYMONTHDAY=1;UNTIL=20270402"],
}
created = svc.events().insert(calendarId="primary", body=event).execute()
```

```python
# Yearly on April 3 indefinitely:
event = {
    "summary": "Car insurance expires",
    "start": {"date": "2027-04-03"},
    "end":   {"date": "2027-04-04"},
    "recurrence": ["RRULE:FREQ=YEARLY;BYMONTH=4;BYMONTHDAY=3"],
}
```

**RRULE patterns for all-day events:**
- `BYMONTHDAY=1` → 1st of each month. Supports `1` (first) through `-1` (last day).
- `BYMONTH=4;BYMONTHDAY=3` → April 3 each year.
- `BYDAY=1MO` → first Monday of the month (for relative weekdays).
- `UNTIL=20270402` is **exclusive**: occurrences on or before `20270402` (i.e. Apr 1) are included; the next day Apr 2 is the boundary.
- **Expanded instances**: listing with `singleEvents=True` expands each occurrence as `baseId_yyyymmdd`. Delete the base event (original ID, no suffix) to remove the whole series.

## Timed Events (with start/end times)

```python
event = {
    "summary": "Team Standup",
    "start": {"dateTime": "2026-10-05T10:00:00-05:00", "timeZone": "America/Chicago"},
    "end":   {"dateTime": "2026-10-05T10:30:00-05:00", "timeZone": "America/Chicago"},
}
```

## Insert Event

```python
created = service.events().insert(calendarId="primary", body=event).execute()
print(f"Created: {created.get('htmlLink')}")
print(f"Event ID: {created.get('id')}")
```

## List Events (time-bounded)

```python
events = service.events().list(
    calendarId="primary",
    timeMin="2026-09-18T00:00:00-05:00",
    timeMax="2026-09-21T00:00:00-05:00",
    singleEvents=True,
    orderBy="startTime"
).execute()

for ev in events.get("items", []):
    start = ev["start"].get("dateTime", ev["start"].get("date"))
    print(f"{start} - {ev.get('summary')}")
```

## List All Calendars (not just primary)

Useful when events might live on a shared/secondary calendar.

```python
page_token = None
while True:
    cal_list = service.calendarList().list(pageToken=page_token).execute()
    for cal in cal_list.get("items", []):
        print(f"  {cal['id']}  —  {cal.get('summary')}")
        print(f"    Primary: {cal.get('primary', False)}")
    page_token = cal_list.get("nextPageToken")
    if not page_token:
        break
```

Then use the desired calendar's `id` as `calendarId` in events operations.

## Search Across All Calendars

```python
for cal_summary, cal_id in calendars:
    events = service.events().list(
        calendarId=cal_id,
        timeMin="2026-09-01T00:00:00-05:00",
        timeMax="2026-10-01T00:00:00-05:00",
        singleEvents=True,
        q="Riot"  # keyword search
    ).execute()
```

## Cross-Person Availability (free/busy)

To find a time two people (or a person + resource) are both free, query
`freebusy` for both calendar ids in one call rather than pulling events and
intersecting by hand:

```python
fb = service.freebusy().query(body={
    "timeMin": "2026-11-05T08:00:00-06:00",
    "timeMax": "2026-11-13T17:00:00-06:00",
    "timeZone": "America/Chicago",
    "items": [{"id": "ldecareaux@nomma.net"}, {"id": "dcooper@nomma.net"}]
}).execute()
busy = fb["calendars"]["ldecareaux@nomma.net"].get("busy", [])
```

**NOMMA / Google Workspace work account:** the work token
(`google_token_work.json`) sees every staff calendar in `calendarList`
(`ldecareaux@nomma.net`, `dcooper@nomma.net`, `mmoore@nomma.net`,
`along@nomma.net`, `jjames@nomma.net`) and free/busy resolves across all of
them — scheduling against another staff member is a plain free/busy query.
Cross-check the `Official Events at NOMMA` group calendar: school-wide blocks
(Open House, tournaments, ceremonies) appear there and bind staff time even
when they are not on the individual's own calendar.

**Pitfall — phone/Conduit copies are thin for work scheduling:** the
iPhone-shared calendar copy can show only a handful of events for a week
while the API shows a full schedule, and it never sees other staff calendars
that are not on the phone. For "find a time X and I are both free" go
straight to the work token; a missing event on the phone copy is absence of
data, not proof the time is free.

## Update an Existing Event

```python
updated = service.events().update(
    calendarId="primary",
    eventId=event_id,
    body=updated_event_body
).execute()
```

## Delete

```python
service.events().delete(calendarId="primary", eventId=event_id).execute()
```

## All-Day → Timed Event Migration

You CANNOT patch an all-day event (uses `"date"` field) into a timed event
(uses `"dateTime"` field) — the API returns `HttpError 400: Invalid start time.`.
You must delete the old event and insert a new one with the correct body:

```python
# Delete old all-day event
service.events().delete(calendarId="primary", eventId=old_event_id).execute()

# Insert new timed event
new_event = {
    "summary": "Three Days Grace",
    "location": "Venue Name, City, ST",
    "description": "Doors: 7:00 PM\nTickets: https://...",
    "start": {"dateTime": "2026-10-23T19:00:00-05:00", "timeZone": "America/Chicago"},
    "end":   {"dateTime": "2026-10-23T23:00:00-05:00", "timeZone": "America/Chicago"},
}
created = service.events().insert(calendarId="primary", body=new_event).execute()
```

If you don't have the event ID handy, list events in that date range, find
by summary, grab the ID, then delete and re-insert.

## Recurring Short Time Blocks (e.g. hourly 5-min check-ins)

A common admin pattern: create multiple recurring short events throughout the
day for quick check-ins, ticket triage, or email sweeps. Each hour gets its
own recurring event because Google Calendar's RRULE doesn't support multiple
start times in a single rule.

```python
import json
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

TOKEN_PATH = "/home/liam/.hermes/google_token_personal.json"
with open(TOKEN_PATH) as f:
    token_data = json.load(f)
creds = Credentials.from_authorized_user_info(
    token_data, token_data.get("scopes", [])
)

svc = build("calendar", "v3", credentials=creds)
cal_id = "primary"
tz = "America/Chicago"

# Create hourly 5-min blocks from 9 AM to 4 PM, Mon-Fri
hours = list(range(9, 17))
for h in hours:
    start = f"2026-07-25T{h:02d}:00:00-05:00"
    end   = f"2026-07-25T{h:02d}:05:00-05:00"
    event = {
        "summary": "📧 Check Email - Tickets",
        "description": "Quick 5-min check of work inbox for IT tickets.",
        "start": {"dateTime": start, "timeZone": tz},
        "end":   {"dateTime": end,   "timeZone": tz},
        "recurrence": ["RRULE:FREQ=WEEKLY;BYDAY=MO,TU,WE,TH,FR"],
        "reminders": {
            "useDefault": False,
            "overrides": [{"method": "popup", "minutes": 1}],
        },
    }
    svc.events().insert(calendarId=cal_id, body=event).execute()
```

### To replace existing blocks

Delete old events by ID before inserting new ones:

```python
for eid in ["old_event_id_1", "old_event_id_2"]:
    svc.events().delete(calendarId=cal_id, eventId=eid).execute()
```

## Calendar Colors

### Predefined Palette Only (No Custom Hex)

Google Calendar API **does not support** arbitrary hex colors for calendar list entries. The `backgroundColor` field in `calendarList` is derived from `colorId` and maps to one of ~24 predefined palette colors. Attempting to set a custom hex (e.g. `#e90909`) via `calendarList().patch()` is silently ignored — the API returns the predefined color for the current `colorId`.

To set a calendar's color, use `colorId`:

```python
# Available color IDs and their hex (from svc.colors().get())
color_palette = {
    '1': '#ac725e',   '2': '#d06b64',   '3': '#f83a22',   # reds
    '4': '#fa573c',   '5': '#ff7537',   '6': '#ffad46',   # oranges
    '7': '#42d692',   '8': '#16a765',   '9': '#7bd148',   # greens
    '10': '#b3dc6c',  '11': '#fbe983',  '12': '#fad165',  # yellows
    '13': '#92e1c0',  '14': '#9fe1e7',  '15': '#9fc6e7',  # blues/teals
    '16': '#4986e7',  '17': '#9a9cff',  '18': '#b99aff',  # blues/purples
    '19': '#c2c2c2',  '20': '#cabdbf',  '21': '#cca6ac',  # grays/pinks
    '22': '#f691b2',  '23': '#cd74e6',  '24': '#a47ae2',  # pinks/violets
}

# Apply color to a calendar
svc.calendarList().patch(
    calendarId=calendar_id,
    body={'colorId': '3'}  # bright red
).execute()
```

### Brightest Common Colors

| Color | Best `colorId` | Hex |
|-------|---------------|-----|
| 🔴 Bright red | `3` | `#f83a22` |
| 🟡 Yellow | `12` | `#fad165` |
| 🟢 Light green | `9` | `#7bd148` |
| ⬜ Gray | `19` | `#c2c2c2` |
| 🔵 Blue | `16` | `#4986e7` |
| 🟠 Orange | `6` | `#ffad46` |

### Custom Hex (Google Calendar Web UI Only)

If the user wants exact hex colors (e.g. `#e90909` for red), they must set it manually in the Google Calendar web UI (calendar settings → color picker → custom). The API cannot push custom hex values.

## Moving Events Between Calendars

There is no native "move" operation in the Calendar API. The pattern is:

1. **Get** the event from the source calendar
2. **Insert** a copy into the target calendar
3. **Delete** from the source calendar

```python
def move_event(svc, source_cal_id, target_cal_id, event_id):
    e = svc.events().get(calendarId=source_cal_id, eventId=event_id).execute()
    body = {
        'summary': e.get('summary'),
        'start': e['start'],
        'end': e['end'],
        'description': e.get('description', ''),
    }
    if 'location' in e:
        body['location'] = e['location']
    svc.events().insert(calendarId=target_cal_id, body=body).execute()
    svc.events().delete(calendarId=source_cal_id, eventId=event_id).execute()
```

Preserves start/end times, description, and location. Does **not** preserve:
- Recurrence rules (recreate on the new calendar if needed)
- Attachments
- Reminders
- Attendees / guest list
- Event colorId overrides

For **recurring events**, get the individual instances (pass `singleEvents=True` when listing) and move each as a standalone event.

## Organizing Events by Calendar (Quadrant System)

A common pattern is to organize events into colored calendars by urgency/importance (Eisenhower Matrix):

| Calendar | colorId | Purpose |
|----------|---------|---------|
| 🔴 Do First | `3` (red) | Urgent + Important — must do today |
| 🟡 Delegate | `12` (yellow) | Urgent, Not Important — hand off |
| 🟢 Schedule | `9` (green) | Important, Not Urgent — plan it |
| ⬜ Eliminate | `19` (gray) | Nice-to-know, no action needed |

**Workflow:**
1. Create the 4 calendars via `svc.calendars().insert(body={'summary': name, 'colorId': cid})`
2. Set colors via `svc.calendarList().patch(calendarId=id, body={'colorId': cid})`
3. Move events from primary calendar to the right quadrant using the read→insert→delete pattern above
4. Delete repeated/low-value events (e.g. excessive email-check blocks) rather than moving them

**User preference pattern encountered in practice:**
- Events involving specific people → 🔴 Do First (e.g. managers, key stakeholders)
- IT onboarding, physical setup tasks → 🔴 Do First
- Licensing discussions, research, email checks → 🟢 Schedule
- Cafe/library/event setup → 🔴 Do First
- Reduce recurring email-check blocks to 2-3/day (morning, lunch, end-of-day)

## Key Pitfalls

- **All-day vs timed**: `"date"` (string, no time) = all-day; `"dateTime"` (ISO 8601) = timed. These are mutually exclusive — you cannot convert one to the other via update/patch; delete + re-insert is required.
- **Exclusive end date**: API end dates are exclusive. An all-day event on Oct 5 has end `2026-10-06`. A Sep 18–20 event has end `2026-09-21`.
- **Token path**: Use the absolute path `/home/liam/.hermes/google_token_{account}.json` where `{account}` is `personal` or `work` — inside Hermes profiles, `~` expands to the profile directory, not the user home. Set `GOOGLE_ACCOUNT=personal` or pass `--account personal` to the CLI script.
- **Timezones**: Always include `timeZone` even on all-day events, or the timezone may default to UTC and shift dates.
- **Multi-account**: Query different accounts by switching the token path. The `GOOGLE_ACCOUNT` env var (set by `--account`) controls which `google_token_{account}.json` is used.
- **No custom hex colors**: Calendar list `backgroundColor` is derived from predefined `colorId`. The API silently rejects custom hex values. Users must set custom colors manually in the web UI.
- **Move = read + insert + delete**: There is no single "move" API call. The read→insert→delete pattern is required, and it does not preserve recurrence, reminders, or attendees.
- **Delete events before reducing clutter**: When removing excessive repeating blocks (like hourly email checks), just delete the extras. Don't try to edit them to "skip" — deletion is cleaner and the calendar stays readable.