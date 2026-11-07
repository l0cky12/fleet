---
name: cis-benchmark-reporting
description: Use when Liam supplies a CIS scan CSV for failure analysis.
version: 1.0.0
author: Hermes
license: MIT
platforms: [linux, macos, windows]
triggers:
  - "CIS benchmark"
  - "checks.csv / checks-2.csv scan export"
  - "what failed and what do I need to improve"
  - "HTML report for IT director / IT directory"
  - "what to fix first / priority roadmap hardening"
---

# CIS Benchmark Scan Reporting

Turn a CIS benchmark scan export into two things this user repeatedly wants: an executive HTML report for IT leadership, and a ranked "fix-first" roadmap.

## User Preferences (always on)

- Deliverables land in a topical project dir: `/home/liam/Projects/<project>/` (e.g. `cis-win2019-hardening/`) — never loose in Projects root.
- Hand the report to the user in chat via `MEDIA:/absolute/path`.
- Director-audience reports: short, action-oriented. Distilled **GPO path + target value**, one-sentence "why it matters". Never include registry rule JSON, command columns, condition/Rules columns, or 500-word rationales.
- A follow-up will ask "what's the highest priority" — have the #1 answer ready.

## Workflow

### 1. Locate and parse the export
- Find the CSV (often `/home/liam/.hermes/attachments/checks-*.csv`). Confirm size/rows first.
- Parse with Python's `csv` module. Compute pass/fail counts from the `Result` column.
- **Never count with grep/awk over the whole row** — Rationale/Remediation text contains the words "passed" and "failed", so naive counts are wrong. There is no exception; always csv-parse and cross-check the count in the report appendix.
- Extract the CIS ID from the `Compliance` JSON column's `cis` key (that is the canonical ref, e.g. `1.1.2`).

### 2. Verify before saying anything
- State totals only after the parse confirms them (last session: 347 checks / 89 passed / 258 failed → 25.6% — all verified by parsing, not by eyeball).

### 3. Build the executive report (delegate with a tight contract)
Dispatch one child per deliverable with an explicit contract: exec summary (total/pass/fail/percent + one-paragraph plain-English posture), risk-theme cards covering EVERY failure, full appendix of all failures, and a brief "passing well" note. Ask for a regenerate script and a failed-only CSV sorted by CIS section. Verify before accepting: HTML row count == parsed failed count, no dupes/omissions, valid HTML.

### 4. Build the fix-first roadmap (second deliverable)
Rank ALL failures into 4 phases; include every row exactly once:
- **Phase 1 — this week (red):** actively exploited / highest risk (see Windows 2019 reference for the current mapping)
- **Phase 2 — 30 days (amber):** network protocol hardening
- **Phase 3 — 60 days:** visibility & admin control (audit, LAPS, UAC, RDP)
- **Phase 4 — backlog:** telemetry/privacy/misc catch-all
Summary header with phase counts + a "start here" note naming the #1 action. Tag per-row applicability: `(DC only)` vs `(MS only)` matters — a DC-only control applied to a member server OU is a mistake.

### 5. Verify the roadmap
Same asserts as step 3: total ranked rows == parsed failed count, ranks sequential 1..N, ref set matches CSV ref set.

## Pitfalls

- **Naive counting lies.** Remediation prose contains the literal words "passed"/"failed"; count from the `Result` column only, with a real CSV parser, and validate the appendix count against it.
- **Directors read distilled GPO paths, not scanner exports.** Lead with what to set and where; keep the why to one sentence. Registry/command internals go in the appendix CSV, never the report body.
- **Hiding failures undermines the deliverable.** There is no "minor/ignore" tier unless the user says so — every failed check appears in the appendix or it is not a complete report. Catch-alls (Phase 4) are fine; omissions are not.
- **Print Spooler/PrintNightmare is the standing #1 for Windows Server CIS scans** (CVE-2021-34527-class, actively exploited, RCE as SYSTEM). But a PaperCut environment means at least one server IS a print server: disable the spooler on DCs, disable spooler remote client connections everywhere, leave the service running on the print server. Stating "disable the spooler" flat is wrong for the print server.
- **DC-only vs MS-only tagging is not cosmetic** — it determines which GPO/OU the fix applies to. Parse it from the title and carry it per row.
- **Count verification is the acceptance gate.** Any report whose appendix row count does not equal the parsed failed count goes back. Same for the roadmap: 258 failures means 258 ranked rows, one rank each.

## References

- `references/windows-server-2019-priorities.md` — Windows Server 2019 phase mapping (theme → CIS sections → top items) and the priority rationale for the highest-risk controls.
