# Hardware pricing research (secondary market / eBay)

## When
User wants hardware purchase recommendations within a budget — used/refurbished gear, multi-vendor comparison, live pricing.

## Distinction
This covers **secondary-market price research** (eBay, resellers) across multiple vendors. For **new** hardware restricted to a single vendor's store, see `vendor-direct-price-research.md`.

## Workflow

1. **Identify candidate model numbers** from the user's requirements or prior research — e.g. specific Cisco SKUs (WS-C3850-24P-S, ISR4331/K9), model series, or feature requirements.

2. **Batch multiple model searches into a single browser_exec call** — each search is an independent page load + extraction step within the same Python code block. This conserves tool iterations and avoids sending the full conversation history on every round-trip. Run models sequentially within the same call, appending results to a local list.

3. **Search eBay for each model** using direct URL format — more reliable than fill_input+click:
   ```
   https://www.ebay.com/sch/i.html?_nkw=<encoded-model-name>
   ```

   When a direct URL errors out (eBay error page), fall back to homepage → fill_input → click:
   ```python
   goto_url('https://www.ebay.com/')
   wait_for_load()
   time.sleep(3)
   fill_input('#gh-ac', '<model search>')
   time.sleep(1)
   js("document.querySelector('#gh-search-btn').click()")
   time.sleep(5)
   ```

4. **Handle error pages gracefully.** eBay sometimes returns an error page on first load. When that happens, re-navigate to the homepage and retry the search, or try a shortened search term.

5. **Extract listings** from eBay's s-card/pagination layout:
   - Target `a[href*="/itm/"]` nodes for listing links
   - Walk up the DOM tree (up to 6 levels) to find the card container with title + price text
   - eBay's card class structure changes periodically, so use text-based extraction (find lines starting with `$`) rather than relying on specific CSS classes
   - Filter out the "Shop on eBay" promo card (id `123456`, title "Shop on eBay") — it is a false positive that appears in every search

6. **Format as price tables sorted lowest-first** with columns: Price, Description, Direct link. Price is the primary sort column for budget-constrained research.

7. **Include learning/practical relevance** for each recommended model — what features make it suitable for the user's stated goal (SDN, L2/L3, certification lab, homelab, etc.).

8. **Synthesize a recommended buy** with budget allocation summary at the end.

## Pitfalls

- **Too-specific SKUs return zero results.** If a full model code like "C9300L-24T-4G-A" returns nothing, try a broader model series search ("Catalyst 9300L 24T") and filter manually.
- **eBay search sometimes error-blank on first attempt.** The direct URL (`/sch/i.html?_nkw=...`) can hit an eBay error page. Don't assume the model isn't listed — retry via homepage navigation then search: `goto_url('https://www.ebay.com/')` → `fill_input('#gh-ac', '<query>')` → `js(\"document.querySelector('#gh-search-btn').click()\")` → wait for results.
- **Do not estimate prices from memory.** eBay prices for used enterprise gear vary widely. Always scrape live prices and link to actual listings.
- **The "Shop on eBay" promo card** (price $20.00, id 123456) appears in every search result set and is not a real listing. Filter it out programmatically.
- **Missing/faulty hardware** — listings for 9300L at suspiciously low prices may have critical components missing (no fans = broken switch). Note condition caveats in the deliverable.
- **Don't recommend a model above budget just because it's newer.** If the 9300L costs $690–$4,900 and the budget is $600, recommend stacking two 3850s instead — the user gets the same SDN/L3 practice for 1/10th the price.

## Format preference (Liam)

When the deliverable contains hardware recommendations with pricing:
- Sort price tables: **cheapest first**
- Every row must have a **direct purchase link** (eBay / store page), not just a model number
- Include the **SDN/learning relevance** of each model — don't just list specs
- End with a **recommended buy** that fits the budget and shows the total cost
- **Anchor against what the user has already spent.** If they said "I've already spent $X", state the remaining budget and frame recommendations against that remainder
- Use live prices scraped during the session, not estimated ranges

## Tool notes

- eBay search responds to direct URLs reliably but the fill_input+click path sometimes fails silently (stays on homepage). Prefer direct navigation.
- eBay's card DOM changes — the current layout uses `s-card`, `s-card__link`, and `su-styled-text` classes. When these change, fall back to text-based extraction (find `$` lines in `parentElement.innerText`).
- Extracting 6–12 listings per model is sufficient for pricing range — no need to paginate.
