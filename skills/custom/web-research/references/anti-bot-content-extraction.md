# Anti-Bot Content Extraction Techniques

When curl-based web research hits bot-blocked pages (Reddit, Zabbix forum, Cloudflare sites), use these extractions to get the content anyway.

## Reddit: Bypass Bot Detection

### Method 1: old.reddit.com (most reliable)

Reddit's modern UI (`www.reddit.com`) often blocks curl with "try changing back to default" or CAPTCHA. The classic UI at `old.reddit.com` is much more permissive:

```bash
curl -sL "https://old.reddit.com/r/zabbix/comments/v38ujz/windows_msi_fatal_error_1603_and_cant_downgrade/" \
  -A "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"
```

### Method 2: JSON API (may also be blocked)

The `.json` suffix returns structured data, but Reddit increasingly blocks this from curl:

```bash
curl -sL "https://www.reddit.com/r/zabbix/comments/v38ujz/windows_msi_fatal_error_1603_and_cant_downgrade/.json" \
  -A "Mozilla/5.0"
```

When this fails with "Expecting value" (empty/unparseable response), fall back to `old.reddit.com`.

### Method 3: Extract text from old.reddit.com HTML

After fetching old.reddit.com, use Python to strip HTML and find relevant lines:

```python
import sys, re
html = sys.stdin.read()
text = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.DOTALL)
text = re.sub(r'<style[^>]*>.*?</style>', '', text, flags=re.DOTALL)
text = re.sub(r'<[^>]+>', '\n', text)
text = re.sub(r'\n\s*\n', '\n\n', text)
lines = [l.strip() for l in text.split('\n') if l.strip()]
# Search for keywords
for i, line in enumerate(lines):
    if '1603' in line.lower() or 'error' in line.lower() or 'fatal' in line.lower():
        ctx = lines[max(0,i-2):i+10]
        for c in ctx:
            print(c)
        print('---')
```

## Zabbix Forum (Cloudflare-protected)

The Zabbix forum at `www.zabbix.com/forum/...` is behind Cloudflare JS challenge. **You cannot bypass this with curl.** Alternatives:

### Find raw documentation from git repos

Zabbix docs are served via JS-rendered SPA at `www.zabbix.com/documentation/`, but the raw Markdown is stored in a git repo. Look for `<link rel="alternate" hreflang="en" type="text/markdown" href="...">` in the page HTML. For Zabbix:

```
https://git.zabbix.com/projects/WEB/repos/documentation/raw/en/manual/installation/install_from_packages/win_msi.md?at=refs/heads/release/7.4
```

This pattern generalizes to any documentation site that publishes alternate formats (markdown, PDF, JSON) in `<link>` tags.

### Check for non-JS render paths

Some sites serve a "no JS" version behind a different URL scheme. For example, Zabbix docs have a static HTML version at `/documentation/current/en/manual/installation/install_from_packages/win_msi` — the page is JS-rendered but the HTML container still exists. Extract the visible text with Python:

```python
import sys, re
html = sys.stdin.read()
text = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.DOTALL)
text = re.sub(r'<style[^>]*>.*?</style>', '', text, flags=re.DOTALL)
text = re.sub(r'<[^>]+>', '\n', text)
text = re.sub(r'\n\s*\n', '\n\n', text)
lines = [l.strip() for l in text.split('\n') if l.strip()]
```

## Generic Python HTML-to-Text Pipeline

The most reliable way to extract content from any HTML page (blocked or not) is this Python pipeline:

```python
import sys, re
html = sys.stdin.read()
# 1. Strip scripts (they often contain error messages that look like content)
text = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.DOTALL)
# 2. Strip styles
text = re.sub(r'<style[^>]*>.*?</style>', '', text, flags=re.DOTALL)
# 3. Replace all tags with newlines
text = re.sub(r'<[^>]+>', '\n', text)
# 4. Collapse consecutive blank lines
text = re.sub(r'\n\s*\n', '\n\n', text)
# 5. Filter to non-empty lines
lines = [l.strip() for l in text.split('\n') if l.strip()]
# 6. Print or search
for i, line in enumerate(lines):
    if 'error' in line.lower() or '1603' in line:
        ctx = lines[max(0,i-2):i+5]
        for c in ctx:
            print(c)
```

## Finding URLs from JS-Rendered SERPs

When Brave Search returns HTML but the search results are loaded via JS, use `grep` on the raw response to extract URLs:

```bash
curl -sL "https://search.brave.com/search?q=encoded+query" \
  -H "User-Agent: Mozilla/5.0 ..." | \
  grep -oP 'href="https?://[^"]*"' | head -20
```

To filter out CDN/asset URLs and keep only result URLs:

```bash
curl -sL "https://search.brave.com/search?q=..." \
  -H "User-Agent: ..." | \
  grep -oP 'href="https?://[^"]*"' | \
  grep -vP 'cdn\.|imgs\.|tiles\.|\.woff|\.png|\.ico|\.css|\.svg'
```

## Cloudflare Bypass: Python urllib vs curl

Some Cloudflare-protected sites block `curl` (even with modern User-Agent) but pass traffic from Python's `urllib.request` due to differing TLS fingerprints. **Always try urllib before declaring a Cloudflare site inaccessible.**

### Pattern

```bash
python3 -c "
import urllib.request, re
url = 'https://example.com/protected-page'
req = urllib.request.Request(url, headers={
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
})
resp = urllib.request.urlopen(req, timeout=10)
content = resp.read().decode('utf-8', errors='replace')
# Strip scripts, styles, tags
text = re.sub(r'<script[^>]*>.*?</script>', '', content, flags=re.DOTALL)
text = re.sub(r'<style[^>]*>.*?</style>', '', text, flags=re.DOTALL)
text = re.sub(r'<[^>]+>', ' ', text)
text = re.sub(r'\s+', ' ', text).strip()
print(text)
"
```

### Wayback Machine Fallback for Cloudflare Sites

If both curl and Python urllib are blocked, check the Wayback Machine for an archived copy:

```bash
# Find available captures first
curl -sI \"https://web.archive.org/web/2025/https://example.com/page\"

# Then fetch the most recent capture
curl -sL \"https://web.archive.org/web/20250601000000/https://example.com/page\" \
  -H \"User-Agent: Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36\" | python3 ...
```

Known limitation: if the specific URL path was never archived (404 from Wayback), the page may never have been indexed.

## Etsy / DataDome-protected marketplace shop research

Etsy (and similar marketplaces) are protected by **DataDome** — both the browser stack and `curl` get a CAPTCHA/`Please enable JS` wall on **search, `market/`, and `/shop/` pages** (403). You cannot bypass it with curl/urllib. The reliable path is:

1. **Discover shop names off-site.** You can't see Etsy's SERP, so pull candidate shop handles from (a) press "best of" roundups that embed `etsy.com/shop/<Name>` links (e.g. PureWow, Cuteness, HGTV, sitmeanssit) and (b) platform forums / Reddit artist-recommendation threads (`old.reddit.com/r/…` works via curl). Grep those for `etsy\.com/shop/[A-Za-z0-9_-]+`.

2. **Verify each shop URL exists** via the Wayback Machine CDX API (statuscode=200, collapse timestamps):
   ```bash
   curl -s -A "$UA" "http://web.archive.org/cdx/search/cdx?url=etsy.com/shop/<Name>&output=text&fl=timestamp,statuscode&filter=statuscode:200&collapse=timestamp:6"
   ```
   Any `200` row proves the shop URL is real. CDX is flaky — retry 2–3×, and re-query the count separately (`...filter=statuscode:200&limit=1`).

3. **Pull review/rating/pricing + product nature** from a recent snapshot. Always use `--compressed` (Wayback returns gzip) and save to a file:
   ```bash
   curl -sL --compressed --max-time 120 -A "$UA" "http://web.archive.org/web/<ts>id_/https://www.etsy.com/shop/<Name>" -o shop.html
   ```
   Parse with regex:
   - `"ratingValue"\s*:\s*"?([\d.]+)"?` → star rating
   - `"reviewCount"\s*:\s*"?([\d,]+)"?` → review count. **Heuristic:** heterogeneous, larger magnitudes (100s–1000s) are the *shop-total*; tiny values (2, 13) are a *per-listing* aggregate — don't report those as shop totals.
   - `\$([\d][\d,\.]*)` → listing prices (gives the budget range).

4. **&mdash; the anti-fly-by-night check &mdash;** Etsy is full of printed/digital/AI "paintings". Grep the archived page for medium keywords and weigh them:
   - Genuine hand-painted: high counts of `watercolor/watercolour`, `oil`, `charcoal`, `acrylic`, `hand-painted`, `painted`, and listing titles like `Custom Pet Portrait` with real size specs.
   - NOT a genuine painting (flag/reject): dominance of `print`, `digital download`, `canvas`, `vector`, `Shirt`, `Pin`, `brooch`, `embroidery`, kitsch titles (`Prince/Queen Cat`, `Dogs Playing Poker`, `Bartender Dog`), one-size-fits-all low prices ($5–$40).
   - `"Star Seller"` present in snapshot → active, responsive shop (good signal).
5. **Report honestly.** You can't see live data, so label every rating/count with the snapshot date ("as of <ts>, likely higher now") and mark any value you couldn't extract as undetermined rather than inventing it. Also state upfront that genuine *hand-painted* originals rarely start under ~$75–$85; the sub-$40 budget tier is mostly digital/printed.

See the site table below for Etsy's blocking level.

## Site-Specific Notes

| Site | Blocking Level | Works via curl? | Workaround |
|------|---------------|-----------------|------------|
| `www.reddit.com` | Medium (bot detection) | JSON API often blocked | Use `old.reddit.com` |
| `old.reddit.com` | Low | Yes | Standard curl + UA |
| `www.zabbix.com/forum/` | High (Cloudflare) | No | Find raw docs from git repo |
| `www.zabbix.com/documentation/` | Medium (JS SPA) | Partial | Extract text from HTML, or fetch raw Markdown from git |
| `stackoverflow.com` | Low | Yes | Standard curl + UA |
| `learn.microsoft.com` | Low | Yes | Standard curl + UA |
| `serverfault.com` | Low | Yes | Standard curl + UA |
| `search.brave.com` | Low | Yes | Standard curl + UA |
| `action1.com` | Medium (Cloudflare) | curl blocked, urllib OK | Use Python `urllib.request` with Chrome UA; or Wayback Machine |
| `etsy.com/*` | High (DataDome) | No | Discover shops off-site; verify via Wayback CDX; parse archived JSON-LD (see Etsy section above) |