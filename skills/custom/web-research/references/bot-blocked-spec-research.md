# Researching product specs when search engines and vendor sites are bot-blocked

Worked example: deep "best rugged smartwatch for an iPhone" research where Google
returned a CAPTCHA, Bing/DuckDuckGo/Startpage/Mojeek all returned filtered
nav-only results, and vendor pages (Garmin, Casio, Amazfit, Suunto, Polar,
Huawei) were JS-rendered shells or returned `Access Denied`/generic 404 to curl.

## Diagnose the block before changing strategy
- `curl -sL <vendor-product-url>` that returns a branded shell of identical byte
  length regardless of URL (e.g. Garmin returned the exact-length "Page not
  found" HTML for every bad product ID) => site requires a real browser / JS.
- `Access Denied` (Casio) => bot protection, curl will not work there.
- A search engine that returns only the navigation chrome (no `#results`, no
  `result__a` anchors) => that engine is filtered from this network; stop
  retrying it and switch engines or go direct.

## Working path: headless Chromium via Playwright-core (Node)
When `browser_exec` has no running Chrome and the harness cannot autostart one,
launch Chromium directly with Playwright-core. Bootstrap:

- Locate `playwright-core` in any local `node_modules` (often inside a package
  manager's `.pnpm/` dir): `find <project>/node_modules -maxdepth 4 -path "*playwright-core/index.js"`.
- Find a bundled Chromium executable under the Playwright cache (e.g.
  `~/.cache/ms-playwright/chromium-*/chrome-linux64/chrome`).
- Launch headless with `--no-sandbox --disable-dev-shm-usage`, navigate to the
  vendor product URL, wait for JS, then collect `document.body.innerText`
  (and optionally click a SPECS tab first by matching an element whose
  `innerText` contains the tab label).
- This rendered live Garmin product pages correctly where curl returned 404
  shells. Garmin's overview (marketing) section already carries the key
  durability claims (water rating, MIL-STD, case material, lens).

## Recover correct vendor product URLs/IDs from the Wayback CDX API
Some Garmin product URLs are `garmin.com/en-US/p/{numericId}`; guessing the ID
404s. When search is blocked, recover the real URL via the CDX API:

```
https://web.archive.org/cdx/search/cdx?url=garmin.com/en-US/p/*&collapse=urlkey&output=json&limit=15&filter=urlkey:.*instinct.*2x.*&filter=statuscode:200
```

`collapse=urlkey` dedupes; `filter=urlkey:<regex>` narrows by model. Read the
`original` field (strip utm params). Do this from Python urllib in a script- or
terminal-curl context; the CDX query can be slow, so give it a generous timeout.

## Verifying specs honestly
- Cite each material spec to the official page you actually fetched, not to a
  search snippet. Attach the URL to the citation ledger at retrieval time.
- If a vendor page is unreachable despite trying (Casio, Amazfit, Suunto in this
  session), label those specs `[unverified]` in the report rather than inventing
  them from memory. Do not present un-fetched model knowledge as verified fact.
- Report which search engines/sites were blocked so the parent agent knows the
  evidence ceiling, and separate general rules-of-thumb from per-model verified
  facts.

## Pitfalls
- Don't burn turns guessing numeric product IDs; go to CDX or the site's own
  `/p/` search/sitemap first.
- Garmin "SPECS" tab click did not add body text beyond the overview in this
  era — don't expect a fully separated spec block; read the overview text.
- Amazon search results do not expose `/dp/` ASINs reliably from an innerText
  scrape; don't rely on it for price/link harvesting.