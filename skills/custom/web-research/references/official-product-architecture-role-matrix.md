# Official product-architecture research: role matrix

Use this reference when a vendor uses overlapping terms such as secondary server, site server, replica, failover node, or application server.

## Evidence workflow

1. Start from the vendor's sitemap or documentation root, not search snippets alone.
2. Follow legacy manual URLs through redirects and cite the final canonical URL.
3. Validate that a response is the requested article by checking title, breadcrumb, article heading, and last-updated date. A stale path can return a branded 404 or homepage shell with HTTP 200.
4. Extract only the article body: isolate `<main>`, parse visible text from the article `<h1>` through the content before comments. Python's standard-library `html.parser` is a dependable fallback when third-party HTML parsers are unavailable.
5. Read separate overview, FAQ/offline, failover, and licensing pages. Benefits are usually in the overview; exclusions and entitlement rules are usually elsewhere.

## Role-matrix fields

For every candidate role, record:

| Field | Question |
|---|---|
| Hosted workload | Does it host queues/agents, the full application, devices, or a database? |
| State | Is state central, cached, partially replicated, or fully shared? |
| Normal path | Which components connect to it during normal operation? |
| Outage path | What continues when the central service or WAN is unavailable? |
| Explicit non-goals | What does the vendor say it does not replace or support? |
| Licensing | Is it included under the primary license, a feature entitlement, or a separate installation? |
| Configuration | Version matching, ports, certificates, load balancer, database, and storage requirements. |

## PaperCut MF example (official source map)

- Secondary print server / Print Provider: `https://www.papercut.com/help/manuals/ng-mf/common/secondary/` and `https://www.papercut.com/help/manuals/ng-mf/common/secondary-multiple-servers/`. Hosts printers and forwards print information to the central Application Server. It is lightweight, can reduce WAN traffic, and leaves data/configuration/management central. It is not a second Application Server or a replicated database.
- Site Server: `https://www.papercut.com/help/manuals/ng-mf/common/site-server/`, `site-server-technical-overview/`, `site-server-offline-policies/`, and `site-server-common-faq/`. Caches key Application Server data for a local site, supports selected MFD/print-release functions during a link outage, and merges local transactions when connectivity returns. It does not replicate the entire database, does not replace Application Server clustering, and does not provide every PaperCut feature offline.
- Application Server Failover: `https://www.papercut.com/help/manuals/ng-mf/common/application-server-failover/` and `application-server-failover-faq/`. This is a distinct active/passive Application Server design using a Layer 4 load balancer, highly available external RDBMS, and persistent shared storage. Only one Application Server is active; the passive server takes over automatically. The internal database is unsupported.
- Licensing: `https://www.papercut.com/kb/Main/MultipleApplicationServerLicensing/`. One production license can cover one Application Server with multiple Site Servers and secondary servers. Separate independent Application Servers may need separate licensing or a license whose entitlements cover all sites; clustering/failover licensing has version-specific activation rules.

## PaperCut answer safeguards

- Say **secondary server** when referring to the Print Provider/remote print-server role; do not call it a “secondary Application Server” unless the source explicitly does.
- Without a Site Server, distinguish basic failure-mode printing from PaperCut feature continuity. Do not imply Secure Print, Find-Me, balances, Release Stations, or policy processing continue during an Application Server outage.
- With a Site Server, check the official offline-function table before claiming support. Print Deploy, Job Ticketing, Mobile Print, payment gateways, scripting, Integrated Scanning, and User Client account selection are examples of features documented as unavailable offline.
- When discussing licensing, separate secondary/Site Server entitlements from multiple independent Application Server deployments and mention that contract/version details can change the answer.
