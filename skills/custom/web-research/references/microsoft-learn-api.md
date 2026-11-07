# Microsoft Learn API Search

Search Microsoft Learn documentation reliably without running into CAPTCHA walls.

## Why Use This

General search engines (Brave, DuckDuckGo, Google) often block curl-based requests with CAPTCHAs or puzzle challenges. Microsoft's own search API never blocks — it's a direct JSON endpoint.

## API Endpoint

```
GET https://learn.microsoft.com/api/search?search=<url-encoded-query>&locale=en-us&scoring=production
```

Returns JSON with a `results` array.

## Pattern

```bash
curl -sL "https://learn.microsoft.com/api/search?search=<encoded-query>&locale=en-us&scoring=production" \
  -H "User-Agent: Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36" \
  | python3 -c "
import sys, json
data = json.load(sys.stdin)
results = data.get('results', [])
for r in results[:10]:
    print(f\"Title: {r.get('title', 'N/A')}\")
    print(f\"URL: {r.get('url', 'N/A')}\")
    print(f\"Description: {r.get('description', 'N/A')[:300]}\")
    print('---')
"
```

## Limitations

- Returns only top ~10-15 results per query
- Description field is truncated; for full content you still need to fetch the page and extract text via python3
- No relevance ranking info — order is Microsoft's own scoring
- Only searches learn.microsoft.com (not broader web)

## When to Reach For This

- Searching Microsoft documentation specifically (Entra ID, Windows, Intune, Azure, .NET, etc.)
- When Brave, DuckDuckGo, and other search engines all block your curl requests
- When you need structured results (titles + descriptions + URLs) rather than raw HTML parsing