# Staff Agenda Filtering for Personal Calendar

Use this when a user pastes a mixed school/work agenda and asks to add **only all-staff items** to their personal calendar.

## Selection rule

Include an item only when the item itself is explicitly labeled `all staff` / `ALL-STAFF`, or is an attendance line explicitly stating all staff (for example, `All staff arrival`). Do not infer that every item under a date header labeled “All Staff” is mandatory for all staff.

Exclude by default:
- `select staff`, invite-only, department-specific, or role-specific sessions
- optional or drop-in items (for example, “stop by when you can”)
- lunch/personal breaks unless the user specifically asks for them
- generic sessions where the pasted agenda references a missing separate table

If an event is not explicitly all-staff but might be intended for everyone, ask only about that event; do not block creation of clearly eligible events.

## Calendar creation workflow

1. Extract eligible items into a compact proposed event list with date, start/end, title, and stated location.
2. Preserve source wording in the title enough to make the event recognizable; remove only redundant audience labels when the calendar is personal.
3. A direct instruction such as “put this in my personal calendar” is authorization to create the extracted events. Do **not** request a redundant confirmation when the eligible events, dates, account, and times are clear.
4. Before creating, search the personal calendar for equivalent events in the same time window to avoid duplicates.
5. Create only the approved/eligible events and directly read them back. Report event titles, dates/times, calendar, and links/IDs.

## Time edge cases

- Use the stated timezone when available; otherwise use the calendar/account local timezone and state it.
- If an arrival line has a start time but no end, set its end at the next scheduled item’s start when that immediately follows it. If no logical boundary exists, ask rather than inventing a duration.
- Do not create all-day events for timed agenda entries.
