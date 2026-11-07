---
name: web-research
description: "Use when searching the web for factual information via curl-based tools — concert/event details, company info, product specs, facts, or data that lives on public web pages."
version: 1.4.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [web, research, official-docs, verification, ms-learn]
    related_skills: []
---

# Web Research

## Overview

Use a source-first workflow: discover authoritative sources, extract the relevant body, verify important claims across independent primary or official sources, and clearly separate documented facts from live-system findings.

## When to Use

- Factual research about products, companies, public information, or technical APIs.
- Official Microsoft Learn or vendor-documentation research.
- A page is blocked, JS-rendered, or difficult to extract.
- Cross-source verification is needed.
- Hardware price research (secondary market / eBay) with live pricing and direct purchase links.

## Prerequisites

Before starting, load `blocked-page-recovery` — the fallback ladder (Wayback, archive.today, API pivot, answer-from-knowledge termination) is needed the moment any URL or search engine returns a 403, CAPTCHA, or bot-wall. Having it in context from the start prevents cycling through dead search engines or guessing blind URLs.

## Source discovery and fallback

1. Prefer the vendor's own documentation, API reference, changelog, or official support material for technical claims.
2. For Microsoft Learn, use the direct search API before general search when the target is Microsoft documentation:
   `https://learn.microsoft.com/api/search?search=<encoded-query>&locale=en-us&scoring=production`
3. If using general search, try Brave, then DuckDuckGo HTML, then StartPage/Bing. After CAPTCHA or puzzle blocking, stop retrying that engine and switch to the target site's search API or direct known URLs.
4. Use a modern Chrome user agent for public fetches.
5. A 403 challenge is not a 404. If a page is Cloudflare-protected, say so; try standard-library urllib or an archived copy only when appropriate.

For Etsy and other DataDome-protected marketplaces (where live shop/search pages are blocked), verify shop URLs and pull review/rating/price data from Wayback CDX + archived JSON-LD. See `references/anti-bot-content-extraction.md` → "Etsy / DataDome-protected marketplace shop research".

For Reddit threads (and other forum/social content keyed by content ID) blocked at the HTML surface — www/old/api.reddit.com bot-wall every anonymous fetch and redlib mirrors are flaky — pivot to archive APIs that mirror Reddit JSON and take the post ID straight from the URL. See `references/reddit-archive-apis.md`.

When researching product specs and ALL search engines are bot-blocked while vendor sites (Garmin, Casio, Amazfit, Suunto, Polar, etc.) are JS-protected: the working path is headless-Chromium rendering via a locally-available `playwright-core` package (when `browser_exec` has no running Chrome) plus the Wayback CDX API to recover correct vendor product URLs/IDs. See `references/bot-blocked-spec-research.md`.

When the user says "go to this site and find Y" — a known URL with a specific page, document, or resource — probe the site's own link structure with curl + Python before browsing blind. See `references/site-probing.md`.

## Official-documentation extraction

- Verify title, breadcrumb, article heading, and canonical URL; a 200 response can still be a branded 404 or shell.
- Extract the article body rather than navigation. Strip scripts/styles and use Python's standard-library HTML parsing when possible.
- For API references, capture exact endpoint, HTTP method, cmdlet, permissions, property names, query options, page-size/pagination rules, and documented role prerequisites.
- Record the source URL and distinguish current documentation from assumptions or tenant-specific behavior.

### Open-source adapter/integration source research

When the official docs for an open-source application's first-party sync adapters
give setup instructions but not exact field mappings or push behavior, the
application's own source code on GitHub is the authoritative reference.
See `references/open-source-adapter-source-research.md` for the extraction
workflow, key source-file patterns (`normalize()`, `extraFields()`, `push()`,
etc.), and version-matching rules.

For Microsoft Entra / Graph read-only diagnostics

For the detailed cmdlet/property/permission bank, use `references/entra-graph-powershell-diagnostics.md`. For AU behavior and restricted management, use `references/entra-administrative-units.md`. For AU-versus-dynamic-group `memberOf` questions, use `references/entra-au-memberof.md`.

For least-privilege recovery of BitLocker keys and cloud-backed Windows LAPS passwords, use `references/entra-device-secret-recovery-rbac.md`. Keep the Entra directory custom-role action, AU scope, Intune RBAC scope/visibility, and AD/legacy-LAPS authorization models separate; explicitly flag that Intune's documented LAPS UI permission grants rotation and is not strict read-only.

When researching a read-only Entra diagnostic:

1. Verify installed Graph PowerShell SDK command names with `Get-Command <cmdlet> -Syntax`; do not guess resource-family names.
2. Use only `Get-*` Graph cmdlets and HTTP GET. Never provide write cmdlets or write requests when the requested scope is read-only.
3. Treat Graph permission consent and delegated Entra authorization as separate requirements. A permission grant does not bypass AU-scoped or restricted-management authorization.
4. Keep direct membership, transitive membership, ownership, directory-role membership, AU membership, and role assignment scope as separate evidence types. Compare object IDs, not display names.
5. For a role-assignable group, read `isAssignableToRole`; do not infer it from naming. For an AU, read `isMemberManagementRestricted`, `membershipType`, `membershipRule`, `membershipRuleProcessingState`, and `visibility`.
6. For PIM, distinguish permanent/direct assignments, active assignment schedule instances, eligible schedule instances, and schedule metadata. Record `assignmentType`, `memberType`, `startDateTime`, `endDateTime`, `status`, and `scheduleInfo.expiration`. Derive expired/inactive from UTC time bounds and status; do not invent a universal Graph `Inactive` state.
7. For password-reset audits, search the relevant activity-name set (`Reset password`, `Change user password`, `Admin started password reset`, `User started password reset`, `User started password change`) and retain `correlationId`, `result`, `resultReason`, `loggedByService`, `initiatedBy`, and `targetResources`.
8. Use `-All` or follow every `@odata.nextLink`. Advanced directory queries may require `ConsistencyLevel: eventual` and `$count=true`; note eventual consistency. Treat permission or endpoint failures as `UNKNOWN`, never as negative evidence.
9. State the live-tenant evidence gap when no authenticated tenant was queried. Graph audit evidence does not prove downstream AD DS password-writeback or connector health.

Typical endpoint-specific read permissions:

```text
AdministrativeUnit.Read.All
GroupMember.Read.All
Member.Read.Hidden                 # only for hidden memberships
RoleManagement.Read.Directory
RoleAssignmentSchedule.Read.Directory
RoleEligibilitySchedule.Read.Directory
User.Read.All
AuditLog.Read.All
```

Use `Directory.Read.All` only where a specific endpoint, such as another user's broad `memberOf`, requires it. Delegated calls also need a supported signed-in Entra role or custom role.

## Cross-source verification

For material claims, prefer two independent sources, including at least one primary/official source.

### Aggregator-to-primary-source linking

When a research deliverable lists items found on aggregator or board sites (job
boards, product directories, listing aggregators), those sites are for
discovery only. The linked URL for each item MUST be the primary or original
source's own page (employer career portal, vendor product page, official
listing), not the aggregator. Verify the item's existence on the primary source
via site-specific search (e.g. `site:<employer-domain> <title>`) or direct
navigation before including it. Items whose primary-source URL cannot be found
are excluded or flagged UNVERIFIED with the primary site's entry page linked
instead.

 For technical facts, cross-check the API operation page against its resource-type or permissions-reference page. When sources disagree, report the disagreement and the exact source/version/date rather than silently merging claims.

### GAMADV-XTD3 authorization questions

For official-only research on GAMADV-XTD3 OAuth scope selection, load `references/gamadv-xtd3-oauth-authorization.md`. Distinguish the terminal selector from Google's consent page, do not invent an `all` scope switch, and report the project's own warning that selecting every scope will probably cause a Google authorization error. Treat `s` as documented selection of all *default* scopes only. Keep GAMADV-XTD3 instructions separate from GAM7 because the former has been replaced and the installed scope catalog/numbering can vary. For documentation-only work, provide a locally read-only help/documentation check rather than triggering `gam oauth create`.

### GAM7 user-management authorization questions

For a GAM7 question contrasting a completed Client OAuth authorization with failed Service Account Domain-Wide Delegation checks, load `references/gam7-oauth-vs-dwd-user-management.md`. Keep the mechanisms distinct, offer only the documented minimal `info user ... quick fields ...` read check for a safe diagnostic, and require both full Directory Users scope and applicable delegated-admin privilege before discussing any mutation.

### GitHub project feature-gap research & cited briefings

When the deliverable is a "how could project X improve for this user + practical tips + recent news" briefing, use `references/github-project-feature-gap-research.md`. It covers the GitHub search + per-item issue/PR API (and its rate limits), sitemap-based Docusaurus docs discovery, confirming a missing feature by grep'ing the rendered doc text, and using item-level dates rather than feed order for the "last 24-48h" news section. Key rule: open/unmerged PRs are roadmap candidates, NOT shipped features — label them accordingly.

### GitHub framework-example audits

When the deliverable is a shortlist of public repositories showing a specific framework's profiles, configurations, or agent roles, use `references/github-hermes-example-audit.md`. Verify the canonical framework identity and exact file paths before ranking candidates; explicitly distinguish official templates, real role distributions, and third-party implementation references. Do not infer a ready-made role profile from a frontend/backend project merely because it uses the framework.

### Microsoft Entra AU dynamic-membership distinction

For an Administrative Unit (AU) request involving a group object ID, explicitly separate: (1) manually adding the group object to an assigned AU, (2) making the AU contain the group's users, and (3) a dynamic group rule versus a dynamic AU rule. Read both the AU dynamic-membership page and the `memberOf` dynamic-group page. The `memberOf` syntax is documented for user/device dynamic membership, while AU dynamic rules currently support users or devices, not dynamically selected group objects. Quote the exact limitation instead of inferring it from the rule builder.

Use this evidence pattern: verify `user.memberOf -any (group.objectId -in ['<group-id>'])`; distinguish the visual rule builder from the advanced Rule syntax editor; label preview status and direct-versus-transitive behavior; and cite that putting a group in an assigned AU scopes the group object, not its members. Never claim that group placement puts the group's users in AU-scoped role scope. For documentation-only questions, provide exact Learn URLs, short verbatim limitation quotes, and no tenant changes or write commands. See `references/entra-administrative-units.md` for the AU/memberOf evidence bank.

### PaperCut / print-management config lookups

For PaperCut NG/MF `server.properties` keystore/HTTPS property names (23.0+/NG 25),
and the caveat that PaperCut's HTML manual topics are JS-rendered shells while the KB
page serves real content, load `references/papercut-ng-keystore-config.md`.

### Vendor-procedure questions — docs-first pattern

When the user asks how to perform a specific procedure within a vendor product
(upgrade, configure, deploy, troubleshoot):
1. Identify the exact product and version — ask if unclear.
2. Locate the official documentation for that specific procedure: manual
   chapters, KB articles, release notes.
3. Verify the URL returns actual documentation content — branded 404s and
   JS-rendered shells are not content.
4. Present the verified documentation URLs as the primary answer.
5. Supplement with curated procedural notes only where the official docs are
   vague, but always lead with the source.

### Vendor troubleshooting — symptom-to-docs grep pattern

When the user reports unexpected behavior from a third-party product (data
not showing up, logs missing, sync failing, config not applying), do not
answer from training-doc memory — the vendor's own FAQ will have the real
sync interval, retention limit, or conditional-logging rule:

1. **Identify the exact product and version.** Ask if unclear.
2. **Fetch multiple vendor documentation sources** — the FAQ, support/KB page,
   release notes, and feature-specific docs. A single page may miss the answer.
3. **Strip HTML to plain text** with `re.sub(r'<[^>]+>', ' ', text)` in
   `browser_exec` — fast and works on any vendor site.
4. **Search for symptom + sysadmin keywords in a single pass.** Build a set:
   `audit log, sync, interval, check-in, upload, retention, report, delay,
   cache, schedule, elevated, log`. Each match typically reveals a buried
   schedule, threshold, or configuration prerequisite.
5. **Cross-reference extracted snippets** against the user's description of
   the problem — the answer is often a default sync interval ("every 4
   hours"), a retention policy, or a scope constraint the vendor documents
   but doesn't surface in the UI.
6. **Present verified documentation as the primary answer** with source URLs.
   Supplement with actionable steps (force-sync command, settings navigation,
   config change) only where the docs are vague or where you can chain them
   from what the docs say.

**Pitfalls:**
- Fetching a single documentation page when the answer is spread across FAQ,
  feature docs, and release notes — always fetch at least the FAQ and one
  feature-specific page.
- Answering from general training data when the vendor's own documented
  sync interval or retention policy contradicts the default assumption
  ("syncs every 4 hours" is not "near real-time").
- Not confirming the user's client/agent version against the docs — a
  documented behavior may apply only to the current version.

### Vendor-direct new-hardware price research (Dell.com etc.)
When the user wants NEW hardware restricted to a single vendor's store on a tight budget: check the vendor's price floor FIRST before catalog extraction; facet URLs on dell.com do not filter server-side; quote base-vs-config prices explicitly and never mix regional pricing. If the vendor floor exceeds budget, present the three-path fallback (stretch to cheapest new config with volume/Premier discount, vendor certified-refurb outlet labeled as refurbished, education/student discounts with their limits). Use-case vetoes (e.g. CLEP/College Board exams exclude Chromebooks) must be stated before suggesting cheaper ChromeOS options. See `references/vendor-direct-price-research.md`.

### Secondary-market hardware price research (eBay / resellers)

When the user asks for hardware purchase recommendations within a budget and is open to used/refurbished gear, the deliverable MUST include **direct purchase links with live prices** — model numbers and price ranges alone require the user to ask for links again.

See `references/hardware-pricing-research.md` for the full workflow: candidate model selection, eBay search strategy, price extraction from s-card layout, filter false positives, price-table formatting, and per-model learning-relevance analysis.

**Standing user preference (Liam):** price tables sorted cheapest-first, every row has a direct purchase link, include SDN/learning relevance per model, end with a recommended buy fitting the budget.

## Certification and technical study references

When the user asks for a study list of technical protocols, ports, commands, or standards, produce a beginner-readable knowledge bank rather than only linking sources. Expand every abbreviation on first use, preserve exact numbers and transport distinctions, and separate high-yield memorization items from secondary detail. For Security+ port questions, use the maintained reference `references/security-plus-ports.md`; verify current exam-version status and cross-check protocol assignments against an authoritative registry such as IANA. Clearly label the result as a study aid, not an official exhaustive exam list.

### Statutory training and compliance quizzes

For a multiple-choice question derived from a legal, safety, or compliance training module, read every option exactly and verify the answer against the authoritative statute, regulation, or official government guidance when the question turns on a legal duty or penalty. Give the selected letter and answer text first; keep the explanation to one sentence unless the user requests more. Training materials may reflect an older statutory version, so flag a material mismatch rather than presenting a current-law conclusion as if it necessarily matches the assessment key. See `references/louisiana-mandated-reporting.md` for the Louisiana Children’s Code / failure-to-report evidence pattern.

## Reporting format

Return a compact evidence table or structured sections with:

- scope/claim;
- exact cmdlet and REST endpoint;
- properties/fields to collect;
- delegated and application permissions;
- pagination/query caveats;
- authorization prerequisites;
- source URL;
- unresolved items and live-tenant limitations.

Do not claim that a tenant result, role assignment, membership, audit event, or remediation is known unless it was actually read from the tenant.

## Common pitfalls

- Assuming a vendor help subdomain exists (`help.X.com`, `support.X.com`) — verify with `getent hosts`/`nslookup` before fetching. A non-resolving subdomain usually means the docs moved, often to a `docs.X.com` subdomain that IS the current official source (example: Vultr's official docs are `docs.vultr.com`; `help.vultr.com` doesn't resolve). A Cloudflare-challenged marketing site (`www.X.com`) may pair with a cleanly-fetchable docs subdomain — don't give up on the vendor's own docs just because the main site throws a challenge. Use DuckDuckGo HTML search (`https://html.duckduckgo.com/html/?q=`) to discover the real doc URLs, then fetch them directly. See `references/vultr-2fa-recovery.md` for a worked example (Vultr account 2FA recovery, exact official URLs).
- Retrying a blocked search engine instead of changing source strategy.
- Treating a branded 200/404 shell as documentation content.
- Inferring AU restricted management from a display name.
- Treating a group inside an AU as proof that its users are AU members.
- Treating a portal role display as proof of exact `directoryScopeId`.
- Treating `/directoryRoles` activated role instances as the full assignment/history inventory.
- Treating an eligible PIM record as active, or a missing active instance as proof that no historical assignment existed.
- Reporting inaccessible or partially returned directory objects as absent.
- Claiming Graph audit logs prove on-premises password-writeback health.
- Mixing documentation-derived facts with live tenant results.
- **Narrating a vendor procedure from training data when official docs are
  retrievable.** The user is a working sysadmin — they want the source to
  follow themselves, not a paraphrase. Lead with verified documentation URLs,
  not a narrated procedure.
- **Supplying model numbers and price ranges without direct purchase links in hardware recommendations.** The user asked for links to see prices — deliver live prices with purchase links as part of the initial response.

### Persona and agent-role candidate review

When shortlisting reusable agent personas (for example `SOUL.md`, `CLAUDE.md`, `AGENTS.md`, or agent prompt files):

1. Rank actual role artifacts above skill-only repositories. Record the exact artifact path and direct GitHub URL for every recommended item.
2. Fetch the raw artifact—not just a search result or README—and confirm it contains operational boundaries, not merely a role label.
3. Assess independently: diagnostic/read-only fit; scripting/automation fit; explicit approval gates for mutations; and overlap with roles the requester already has.
4. Treat a repository push date as a maintenance signal, not proof that the selected artifact recently changed. Capture a live ref/SHA when a durable snapshot is useful.
5. Re-check availability immediately before delivery. If an artifact or repository becomes disabled/inaccessible after discovery, exclude it from recommendations or label it inaccessible; do not rely on an earlier raw-file response.
6. For privileged Linux or infrastructure personas, recommend an approval-gated adaptation rather than verbatim adoption unless the artifact clearly separates read-only investigation from reversible and destructive remediation.

## Verification checklist

- [ ] Official source found and URL verified.
- [ ] Exact method/cmdlet and endpoint captured.
- [ ] Permissions separated into delegated/application and least/high privilege.
- [ ] Relevant properties and query semantics captured.
- [ ] Pagination and eventual-consistency behavior captured.
- [ ] Authorization prerequisites and hidden/restricted behavior noted.
- [ ] Live findings separated from documentation findings.
- [ ] No write operation included in a read-only deliverable.
- [ ] Unresolved items are explicit.
