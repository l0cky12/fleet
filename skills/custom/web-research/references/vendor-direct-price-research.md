# Vendor-direct price research (Dell.com worked example)

## When
User wants to buy hardware NEW, restricted to a single vendor's own store (e.g. "only search dell.com"), within a budget range.

## Lessons from the Dell.com session (Aug 2026)

1. **Budget feasibility check first, before catalog extraction.** For mainstream vendors (Dell/HP/Lenovo), the cheapest NEW machines commonly start far above sub-$400 budgets. Verify the vendor's floor price early (search `site:vendor.com "<model>" price "Dell Price"` style queries, or read the catalog page) so you can tell the user up front that nothing exists in their range instead of grinding through filters.
2. **Catalog/facet URLs often don't filter server-side.** Appending facet params like `?facets=price:200~400` to `dell.com/en-us/shop/dell-laptops/scr/laptops` returned the same unfiltered page. Price filtering that works in the browser's JS layer cannot be reproduced by plain fetch. Don't trust a facet URL to have narrowed results.
3. **Product pages extracted via static fetch may show a different config's price than the one the user saw** (e.g. Dell 14 DC14250 showed $1,229.99 for the "used/scratch-and-dent" variant URL while "Build your own Starting at $779.99" appears elsewhere; Dell 15 DC15250 base = $759.99). Always report the *starting/base* price AND the specific configuration you quote, and label which.
4. **Region matters.** Same model number (DC14250) is £398.99 on Dell UK but $1,229.99 on Dell US for different configs. Never mix regional prices.
5. **Good fallback structure when vendor-direct exceeds budget** — offer exactly three paths:
   - Stretch to vendor's cheapest new model that meets the use case (note volume/Premier/business pricing can cut 5–10%).
   - Vendor's certified-refurb outlet (e.g. outlet.dell.com) — closest-to-new within budget, still warrantied; label it as refurbished, not new, and let the user decide.
   - Vendor education/student discount programs (note per-order and per-year purchase limits, e.g. Dell: 2 discounted items/order, 2 orders/student/year).
6. **Use-case constraints can veto deals:** for exam/testing laptops (CLEP/College Board), Chromebooks are excluded (lockdown browser won't run on Chrome OS) and Windows 10/11 with admin rights is required. State these requirements before recommending Chromebook-priced savings.

## Tool notes
- dell.com catalog and product pages extract acceptably with plain web_extract (no CAPTCHA), but variant-stack JS means quoted prices must be cross-checked with a `web_search` on the exact model code (`site:dell.com <model> price`) to catch which configuration is priced.
- Newegg/refurbisher listings (search results) are fine as market-rate sanity checks but the deliverable must stay within the vendor-direct constraint if the user imposed one.

## Pitfalls
- Don't present a refurbished option as satisfying a "new only" requirement — label and let the user choose.
- Don't quote a "Starting at" price as the price of a fully-specified configuration.
- Don't loop retries on facet URLs that silently ignore the filter; fall back to search + direct product pages.
