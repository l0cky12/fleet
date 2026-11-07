# GitHub Project Feature-Gap Research & Cited Briefing

Use when tasked with researching a product/project (typically a GitHub repo) and producing a
cited briefing that maps its current state to ONE specific user's needs (e.g. "3 ways X could
improve for this user + practical tips + recent news"). Verified during a Hermes-Agent deep
dive (2026-08-12, unauthenticated GitHub API).

## Source hierarchy (prefer primary)
1. GitHub API on the repo itself (issues/PRs/releases)
2. The vendor's official docs site
3. Vendor release notes / changelog
4. Live RSS/Atom news feeds ONLY for the "last 24-48h" headline section

## GitHub API patterns (public repos, no auth needed)
- Repo info: `https://api.github.com/repos/{owner}/{repo}` -> stars, open_issues_count,
  pushed_at (recent push = activity signal).
- Releases: `.../releases?per_page=5`; take `releases[0]["body"]` for the changelog
  highlights and the embedded PR numbers to cross-reference.
- Issue/PR search: `https://api.github.com/search/issues?q=<url-encoded>&per_page=N`.
  Scope to the repo with the `repo:{owner}/{repo}` qualifier. **Search returns both PRs and
  issues** — open unmerged PRs are the strongest evidence that a feature is on the roadmap
  but NOT shipped.
- **Rate limits are per-endpoint-namespace.** `/search` rate-limits separately and throws
  `403` fast when unauthenticated (~10/min). When search 403s, DO NOT retry in a tight loop —
  fall back to fetching individual items: `.../issues/{n}` and `.../pulls/{n}` (the pulls
  endpoint is distinct from issues), which have a much larger budget. Sleep ~1s between
  individual fetches. Back off and re-issue later if still limited.
- `issues/{n}` also returns PRs (with `state`, `title`, `body`); use `pulls/{n}` when you
  believe the number is a PR. A crude numeric threshold (e.g. "pulls if n > 9000") is fine
  for bulk classification; confirm by content.
- **Judgment rule:** an open/unmerged PR is NOT a shipped feature. In a "what could improve
  for this user" briefing, present open PRs + feature-request issues as *candidates* the user
  could track or request, and label them "open/unmerged." Never present roadmap-as-shipped.

## Official docs (Docusaurus) extraction
- Most vendor doc sites run Docusaurus. Fetch the sitemap to discover real URLs instead of
  guessing paths: `https://<docs-host>/docs/sitemap.xml` -> `<loc>` entries (grep for your
  topic keywords).
- A 200 response is often a nav-dump: Docusaurus injects a huge sidebar + scripts before the
  article body. Strip `<script>`/`<style>` then all tags, collapse whitespace, then search the
  text for key phrases — the body is buried below navigation.
- To CONFIRM a feature is missing from the shipped product, grep the rendered page text for
  the term (e.g. searching "Tasks" with 0 hits on the Google-Workspace integration doc
  confirmed Tasks support was not yet shipped). Absence-of-evidence from the docs + presence
  of open PRs is a strong, honest "not yet shipped" finding.

## No-browser / API-rate-limited fallback: scrape GitHub HTML (verified 2026-08-14)
Only the search API 403s; other endpoints (`issues/{n}`) have a larger budget. Two more fallbacks:
- **Pull the full OPEN issues list in one shot** from the HTML list page instead of search hits:
  `curl -A "Mozilla/5.0" 'https://github.com/{owner}/{repo}/issues?q=is%3Aissue&page=N'` then regex
  `href="/{owner}/{repo}/issues/(\d+)"[^>]*>(.*?)</a>` for (number, title), stripping tags. This
  reveals many open issues the query string misses — great when you don't yet know the search terms.
- **In grepped issue/PR HTML:** state marker `octicon-issue-opened` -> OPEN,
  `octicon-issue-closed` -> CLOSED (matches hidden JSON fields reliably). `<meta
  property="og:description">` carries the issue body summary without loading more than the one page.
- **RSS titles that come back empty from a regex `<title>`** usually have the text wrapped in CDATA
  or nested elements. Stop regex-parsing feeds — decode with `xml.etree.ElementTree.fromstring` and
  read the `title` child of each `item`/`entry` (worked for The Record AND The Hacker News).
- THN also serves `https://thehackernews.com/feeds/posts/default` (Atom) — use it if the feedburner
  mirror is stale or blocked.
- A local browser backend isn't always running in this environment; for read-only research the plain
  `curl` + Python-stdlib path above is fully sufficient — it is NOT a reason to abort a research task.

## News feeds: rely on item-level dates, not headline order
- Feed order is NOT proof of the "last 24-48h" window. Pull each item's `<pubDate>` (RSS) /
  `<updated>` (Atom) and verify it falls in-window before citing it as recent.
- Workable feeds (verified 2026-08-12): The Hacker News `https://feeds.feedburner.com/TheHackersNews`
  (RSS items with `<pubDate>`), TechCrunch category feeds, The Register `.atom` feeds
  (`https://www.theregister.com/<section>/headlines.atom`).
- Some feeds are blocked/absent — BleepingComputer returned 403 and TechCrunch's cloud
  category 404. Report which sources were unreachable rather than inventing an item.
- Classify picked items into the requested buckets (cybersecurity / AI / sysadmin-cloud) and
  prefer the one most actionable for the audience (e.g. a Linux signing-key revocation for a
  Debian admin).

## Reporting honesty rules
- Never fabricate issue numbers, PR numbers, or URLs. If a citation can't be verified, describe
  the finding generically and flag "unverified."
- Separate "verified with an explicit date/timestamp from a primary source" from "current
  headline, no confirmed timestamp."
- Map EVERY finding to the user's concrete situation ("this addresses your daily morning cron
  because…"), never as a generic feature list — that's what makes the briefing useful.
