---
name: daily-digest-automation
description: Build daily briefing cron from Google and free web sources.
category: productivity
version: 1.0.0
author: praxis-orchestrator
license: MIT
metadata:
  hermes:
    tags: [cron, briefing, digest, google-api]
    related_skills: [google-api-direct, cron-maintenance]
---

# Daily Digest / Morning Briefing Automation

Build cron-delivered daily briefings that gather data from Google APIs and free/open web sources and deliver as formatted markdown to a Hermes chat channel (WebUI, Telegram, etc.).

## When to use

User asks for a recurring morning briefing, daily digest, or any cron job that pulls multiple data sources (Tasks, Calendar, weather, news, history, quotes, email) into a single formatted report.

## Procedure

### 1. Identify briefing sections

Ask the user which data sources they want. Group into two tiers:

| Tier | Auth required | Examples |
|------|---------------|---------|
| **Google API** | OAuth tokens | Tasks, Calendar, Gmail (personal + work), Drive |
| **Free web** | None | NWS weather, Wikipedia OnThisDay, quotes, news RSS |

Batch related questions (Tier-free first, then token-based) — let the user approve recommendations rather than enumerating every option raw.

### 2. Verify Google tokens first

Before building, test viability of every required token. Known paths:
- Personal: `/home/liam/.hermes/google_token_personal.json` (Tasks + Calendar + Gmail + Drive scopes, usually healthy)
- Work: `/home/liam/.hermes/google_token_work.json` (known to expire/go missing — test with gmail label probe before depending on it)

Test with a single Python probe using `google.oauth2.credentials.Credentials` + `google.auth.transport.requests.AuthorizedSession`. Token `expired && refresh_token` can self-heal. If file missing, the briefing must degrade gracefully with a notice line rather than failing.

**Pitfall:** The existing `ticket_to_task.py` hardcodes `HERMES = "/home/liam/.hermes/profiles/orchestrator"`, and all token accesses go via `os.path.join(HERMES, "..", "..", token_filename)` — replicate this absolute-path pattern. Tokens live under `/home/liam/.hermes/`, not under the profile subdirectory.

### 3. Choose data sources

For each section, pick the cheapest reliable source (no API key, no registration):

**Weather (US locations only):** NWS API (`api.weather.gov`). Requires `User-Agent` header. Use the points endpoint with lat/lon coordinates:
```
GET https://api.weather.gov/points/{lat},{lon}
→ follow `forecast` URL → gridpoint forecast
→ optionally GET `observationStations` + latest observation for current conditions
```
Get coordinates from the city name via a one-time lookup. No key needed.

**On This Day (history):**
```
https://api.wikimedia.org/feed/v1/wikipedia/en/onthisday/selected/{MM}/{DD}
```
Returns events with year and text. Pick 3–4 notable ones. No key. Fetch with `urllib.request` (stdlib).

**Quote of the Day:** `https://zenquotes.io/api/today` — returns `[{q, a}]`. Free, no key, no rate limit for daily use.

**News headlines (US):** Google News RSS:
```
https://news.google.com/rss?hl=en-US&gl=US&ceid=US:en
```
Parse with `xml.etree.ElementTree` (stdlib). Grab top 5 `<title>` items. Skip the first item (it repeats the feed title). No key.

**Fallback for non-US:** If user is not in the US, NWS doesn't cover them. Offer Open-Meteo (`api.open-meteo.com`, free, no key) for weather, and the user's local news RSS.

### 4. Google API calls — read-only constraints

Use `googleapiclient.discovery.build` with existing token credentials (reuse `load_credentials` pattern from existing scripts like `ticket_to_task.py`):

- **Tasks:** `tasks.tasklists().list()` → iterate lists, then `tasks.tasks().list(tasklist=id, showHidden=False)` per list, filter non-completed. Flag items due today.
- **Calendar (personal):** `calendar.events().list(calendarId='primary', timeMin=..., timeMax=..., singleEvents=True, orderBy='startTime')` — time bounds in RFC3339 with America/Chicago offset.
- **Gmail (work):** `messages().list(userId='me', q='is:unread to:it@nomma.net', maxResults=15)` → `messages().get(id, format='metadata')` per message for from/subject/date only. Never fetch body content. Never use gmail.send.

**Always-on rules (never violated):**
- Read tokens, never write tasks/events/messages. No creates, updates, deletes, sends, or draft saves.
- Never print token file contents to stdout or logs.
- Work Gmail query within the user's org domain only (`to:domain` filter).

### 5. Build the collector script

Prefer a **single Python file**, no config files, no CLI args, `no_agent=true` cron delivery (stdout is the output):

```python
#!/usr/bin/env python3
"""morning_briefing.py — daily digest collector"""

def section_header(name, emoji=""): ...
def fetch_tasks(): ...
def fetch_calendar(): ...
def fetch_weather(): ...
def fetch_history(): ...
def fetch_quote(): ...
def fetch_news(): ...
def fetch_work_email(): ...

def main():
    print(section_header("Morning Briefing — 1 Oct 2026"))
    fetch_tasks()
    fetch_calendar()
    # ... each wrapped in try/except

if __name__ == '__main__':
    main()
```

**Ponytail/lazy rules:**
- Single file. No new package dependencies (stdlib + already-installed googleapiclient).
- Each section in its own `try/except` — one failure prints an inline error notice and continues.
- No CLI args, no argparse. The cron job passes nothing.
- Format as markdown printed to stdout. No log files, no temp files.
- One `if __name__ == '__main__':` block at the bottom.

### 6. Wire the cron job

Use `cronjob_manage`:

```
action: create
name: "Morning Briefing"
schedule: "every day 6:30am"  # or natural language
script: morning_briefing.py  # relative to scripts/ dir; resolves under ~/.hermes/profiles/orchestrator/scripts/
no_agent: true               # stdout delivered verbatim
deliver: origin              # back to the chat where the cron was created
attach_to_session: true      # user can reply and continue the conversation
```

**Pitfall:** `deliver: origin` posts to the current chat only at creation time. Test a `run` before relying on it across sessions.

**Pitfall:** `no_agent=true` scripts run as the hermes web user (hermeswebui), but Google tokens are at `/home/liam/.hermes/`. The script must use ABSOLUTE paths — the cron worker's HOME is the profile directory, not `/home/liam/`.

### 7. Verify

Before setting the cron live:
1. Run the script once: `python3 /home/liam/.hermes/profiles/orchestrator/scripts/morning_briefing.py`
2. Confirm exit code 0 and all sections printed (even if degraded sections show notice lines).
3. Confirm no Google mutation occurred (no created tasks, events, or sent messages) by reading back the first page of Tasks and Calendar and confirming no spurious entries.
4. Use `cronjob_manage action=run` to fire it once and check delivery.

## Pitfalls

- **NWS API requires User-Agent header:** Without it the API returns 403. Use a descriptive UA like `"hermes-briefing/1.0"`.
- **Work token is fragile:** `/home/liam/.hermes/google_token_work.json` has a history of expiry/deletion. The script MUST detect missing file and print a clear notice, not throw.
- **Google News RSS:** The first `<title>` is always the feed title ("Google News"). Skip it when collecting top 5.
- **ZenQuotes rate limit:** Free tier allows ~1 req/sec for daily use. For a cron firing once daily this is never hit.
- **Wikipedia OnThisDay:** Uses MM/DD zero-padded for both. For January 5, path segment is `01/05`. Use `strftime('%m/%d')`.
- **America/Chicago timezone:** Calendar events and briefing timestamp need `pytz` or `zoneinfo` (stdlib in Python 3.9+). Use `zoneinfo.ZoneInfo("America/Chicago")`.
- **Google token expiry auto-refresh:** After refreshing, persist the updated token JSON back to the same file so the next cron tick gets the refreshed version. Existing `load_credentials` in `ticket_to_task.py` handles this already.

## Related skills

- `google-api-direct` — detailed patterns for Google API auth and calls (Tasks, Calendar, Gmail)
- `cron-maintenance` — fixing broken cron jobs (separate class from building new ones)