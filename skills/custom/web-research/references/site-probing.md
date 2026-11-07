# Site-probing: find a page on a known website

When the user says "go to site X and find Y" — a page, document, or resource inside a known URL — probe the link structure with curl first rather than browsing blind.

## Workflow

1. **Fetch the homepage or likely subpage** with curl:
   ```
   curl -sL https://example.com/path -o /tmp/page.html
   ```

2. **Extract all link-text/href pairs** with Python:
   ```python
   import re
   html = open('/tmp/page.html').read()
   for m in re.finditer(r'<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>', html, re.S):
       txt = re.sub(r'<[^>]+>', '', m.group(2)).strip()
       if txt: print(f'{txt[:60]} -> {m.group(1)}')
   ```
   This prints visible link text alongside the href, letting you spot the right link by what the user sees.

3. **Grep for likely keywords** — the resource name, year, category: `calendar`, `2026-2027`, `handbook`, `schedule`, etc.

4. **Recurse into promising subpages**: re-curl the most likely path and repeat steps 2–3.

5. **Check the sitemap** if the site has a `/Site-Map` page — it lists every path in one HTTP round.

6. **Once the target URL is found**, open it in the bot screen browser via the DevTools API:
   ```
   PORT=$(cat ~/.hermes/bot-desktop/browser-profile/DevToolsActivePort)
   curl -s -X PUT "http://127.0.0.1:$PORT/json/new?<found-url>"
   ```

7. **Verify it loaded** by listing tab titles:
   ```
   curl -s http://127.0.0.1:$PORT/json | python3 -c \
     "import json,sys; [print(p['title']) for p in json.load(sys.stdin) if p['type']=='page']"
   ```

## Pitfalls

- **Branded 404**: a 200 response can be a branded error page — check the title/heading after opening, not the HTTP status alone.
- **User-agent**: some CMS sites serve different navigation to curl vs a browser. If the page looks sparse, retry with `-A 'Mozilla/5.0 (X11; Linux x86_64)'`.
- **JS-rendered navigation**: if curl returns only a skeleton (no real links), fall back to `computer_use` / `browser_exec` for JS-rendered pages.
- **Page title mismatch**: confirm the title in the browser matches what you were asked to find. A generic title ("Google Docs") means the document loaded but verify the actual content.
