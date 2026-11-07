# Worked Example: Verifying a Concert Date/Venue

## Scenario

Confirm: "Beartooth concert on December 7, 2026 at The Fillmore, New Orleans, LA"

## Step-by-step

### 1. Encode query and pick search engine

```
Query: Beartooth December 7 2026 Fillmore New Orleans
Engine: Brave Search (Google blocked curl; DuckDuckGo blocked curl)
```

### 2. Search and extract result links

```bash
curl -sL "https://search.brave.com/search?q=Beartooth+December+7+2026+Fillmore+New+Orleans" \
  -H "User-Agent: Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36" \
  | grep -oP 'href="https?://[^"]*"'
```

Result links found:
- `https://www.setlist.fm/show/2026-12-07/the-fillmore-new-orleans-la-1bb71da4.html` — confirmed date + venue
- `https://www.axs.com/events/1457426/beartooth-tickets` — ticket vendor page, behind Cloudflare
- `https://thefillmorenola.com/` — venue website, JS-rendered

### 3. Extract SERP snippets for confirmation

```
grep -oiP '(?:Beartooth|December|Fillmore|New Orleans|doors|ticket|show|time|price|sale)[^<]{0,200}'
```

Key snippets returned:
- "Upcoming Beartooth Concert Setlist at The Fillmore, New Orleans on December 7, 2026 | setlist.fm"
- "Beartooth show at The Fillmore, New Orleans, LA on December 7, 2026"

### 4. Cross-reference

| Source | Confirms Date | Confirms Venue | Confirms Time/Price |
|--------|:------------:|:--------------:|:-------------------:|
| Brave Search snippet | ✅ Dec 7, 2026 | ✅ The Fillmore, NOLA | ❌ |
| setlist.fm URL | ✅ 2026-12-07 in URL | ✅ fillmore-new-orleans-la | ❌ |
| AXS event page URL | ❌ (blocked) | ❌ (blocked) | ❌ (Cloudflare) |
| Venue website | ❌ (JS-only) | ❌ (JS-only) | ❌ (JS-only) |

**Verdict:** Date and venue confirmed. Tickets on AXS (event 1457426). Time and pricing unavailable without a browser.

### 5. Handling blockers

- AXS returned HTTP 403 with `cf-mitigated: challenge` — Cloudflare, not a dead link
- setlist.fm future-show page returned 404 (not yet published) — the URL existing in search results is the confirmation signal
- The Fillmore NOLA site is a Next.js SPA; no `__NEXT_DATA__` or embedded JSON found in initial HTML

# Worked Example: Retrieving a Played Setlist (Songs)

## Scenario

"Find what songs Pennywise played at Riot Fest 2026."

## Step-by-step

### 1. Search for the setlist.fm artist page

Search for `<Artist> <event> setlist` — setlist.fm is the canonical source. The artist aggregate URL is `setlist.fm/setlists/<artist-slug>.html` (e.g. `pennywise-13d689c1.html`).

### 2. Fetch the artist page and find the target show

When `web_extract` is unavailable (backend not configured for extraction), use terminal-based scraping:

```bash
curl -sL -A "Mozilla/5.0 (Windows NT 10.0; Win64; x64)" \
  "https://www.setlist.fm/setlists/pennywise-13d689c1.html" -o /tmp/pw.html
```

Strip scripts/tags and find the target show using Python:

```bash
python3 - <<'PYEOF'
import re, html
t = open('/tmp/pw.html').read()
t = re.sub(r'<script.*?</script>', '', t, flags=re.S)
t = re.sub(r'<[^>]+>', '\n', t)
t = html.unescape(t)
lines = [l.strip() for l in t.splitlines() if l.strip()]
s = '\n'.join(lines)
i = s.find('<Event Name>')   # e.g. 'Riot Fest Chicago 2026'
print(s[max(0,i-800):i+2500])
PYEOF
```

Look for the show's relative URL in the output, e.g. `href="../setlist/pennywise/2026/douglass-park-riot-stage-chicago-il-7b72866c.html"`. Expand to `https://www.setlist.fm/setlist/pennywise/2026/douglass-park-riot-stage-chicago-il-7b72866c.html`.

### 3. Fetch the individual show page

```bash
curl -sL -A "Mozilla/5.0 (Windows NT 10.0; Win64; x64)" \
  "https://www.setlist.fm/setlist/pennywise/2026/douglass-park-riot-stage-chicago-il-7b72866c.html" \
  -o /tmp/pwrf.html
```

Parse the setlist section:

```bash
python3 - <<'PYEOF'
import re, html
t = open('/tmp/pwrf.html').read()
t = re.sub(r'<script.*?</script>', '', t, flags=re.S)
t = re.sub(r'<[^>]+>', '\n', t)
t = html.unescape(t)
lines = [l.strip() for l in t.splitlines() if l.strip()]
s = '\n'.join(lines)
i = s.find('Setlist')
print(s[i:i+1000])
PYEOF
```

The song titles appear as plain text in the printed output, each on its own line under the "Setlist" heading — these are the songs played.

### 4. Identify incomplete submissions

If the page displays "Setlist incomplete" after the songs, the set has not been fully confirmed. Report the known songs and note the limitation — never fill gaps by guessing from other shows.

## Key rules

- setlist.fm is the most reliable source for what songs were actually played (user-submitted, community-verified).
- An `incomplete` flag means NOT all songs are known — do not fabricate a full setlist from other shows the artist played that year.
- The artist aggregate page lists all known shows; click through to the specific date for the setlist.
- Individual show pages for future/upcoming events may return 404 — the URL existing in search results IS the confirmation signal that the show exists.
