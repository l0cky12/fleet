---
name: snipeit-csv-audit
description: Use when Liam supplies a Snipe-IT Assets CSV to audit.
tags: [snipe-it, audit, csv]
---

# Snipe-IT Assets CSV Audit

Read-only deep audit of a Snipe-IT **Assets export (all fields)**. Output feeds the approve-then-apply workflow of the cart-based inventory rebuild runbook (phased runbook drafted 2026-10-16; sandbox CT146 192.168.1.138:8080, prod NOMMA-Snipe-IT on NOMMA-HV03 — never written by this audit).

## Communication (Liam's standing preference)

Liam repeatedly asks for things explained "better" / "like I am 5 years old".
Lead every finding and every step with a plain-English, tiny-words statement
of the problem, then the exact click-path. One step at a time; do not
front-load the whole plan. Give exact counts with per-record evidence — he
acts on the steps, so every instruction must be executable in the UI as
written.

## Contract (agreed with Liam 2026-10-16)
1. He supplies the CSV; never fabricate columns or assume field names — inspect actual headers first and state them back.
2. Finding categories (all): duplicate assets by serial and asset-tag collisions; missing serials; stale/impossible assignments (user departed/suspended, Deployed with no user, checked-out with no checkout record); naming inconsistencies (models/locations/status labels); missing purchase/warranty data; status-label anomalies.
3. Deliverables: review CSVs (one per finding category, row-level evidence: asset tag, serial, reason, suggested action) plus a prioritized cleanup summary ranked by risk and effort.
4. Read-only: the audit never writes to Snipe-IT. Any apply step is a separate approved phase using the runbook's --dry-run/--apply pattern.
5. Verification standard: every finding computed by script in a uv venv (PEP 668), every count recomputed and cross-checked, row-level evidence per finding, uncertainty labeled. Before presenting, run an independent second-model review of the summary (independent-second-model-review skill) and reconcile discrepancies.
6. Work in /home/liam/Projects/snipeit-cleanup (never loose files in Projects root); scripts + reports live there.

## Data-shape lessons (2026-10-16 run, all verified)
- Snipe-IT custom asset reports have duplicate header names (Address x4, City/State/Country/Zip x2, Notes x2, Type x2, URL x2) and quoted Notes with embedded newlines (physical lines > records). Disambiguate positionally (`name#<occurrence>`); parse with stdlib csv, never line-split.
- "Missing / Stolen (undeployable)" labels can be bulk-applied (44% of NOMMA fleet); treat their real-world meaning as unverifiable from CSV, note 441 still carry Checkout Date.
- counts.json from the audit subagent uses filename-without-.csv keys; reconcile against that shape.
- Host has no claude/codex CLI: second-model review falls back to a fresh-context reviewer subagent that recomputes all counts from the raw CSV with its own stdlib implementation (PASS = all claims reproduced). Label the same-model limitation honestly.

## Follow-up pass when Liam answers open questions

After delivery, Liam answers the open questions (real-world meaning of bulk labels,
which rows are typos, user-defined exceptions). Run a second read-only supplement
pass: reclassify affected rows by the user's rule, record the rule verbatim in a
`supplement.md` (plus `supplement_counts.json` reconciling exactly against the new
CSVs), and verify every headline count with a second method.

Model-matched user rules (e.g. "these models may stay unchecked") are free-text
substring matches and over/under-match by design. Always report (a) the exact model
strings that matched, and (b) the near-misses that did NOT (e.g. `3400` rule matched
`Dell Chromebook 3400` but also `Dell Latitude 3400`, and missed `Dell Chromebook
3445`) — the user must confirm the rule caught the right devices before any apply
phase. Don't silently extend the rule to near-misses.

## Actionable follow-up steps

Cleanup handoff to Liam uses direct asset links from the export's URL column,
pattern `https://inv.nomma.tech/hardware/{ID}` — give him the link per asset rather
than asking him to search.

Priority order agreed for his data (each batch verified against the predicted
counts before the next):
1. Security hygiene: flag plaintext credentials in asset notes — anyone who can
   re-export the report sees them.
2. Physical serial checks: flag duplicate pairs for on-site sticker confirmation
   before editing; flag blank serials for a walk-through.
3. Status-label contradictions: BEFORE bulk-editing, pull the Status Labels
   admin page and check each label's TYPE (Deployable vs Pending vs ...). What
   the export shows for an asset derives from the label's type, not the asset's
   assigned user — a theory of "one label fixes everything" is usually wrong.
   Verify the arithmetic against the export before advising per-asset relabels.
4. Checkout assignment batches: sandbox-dry-run first, then spot-check ~10
   records, user approval, apply to prod.
5. Archive retire batch: reversible (un-archive is one click). Call out that a
   batch may sweep recently-active assets; that is harmless because reversal is
   one click.

After every batch: re-export the SAME custom report, diff every changed ID
against the predicted counts — not vibe-check the totals.

## Delegation
Delegate the script-building + analysis to a coding specialist (forge) with this contract inline; route the independent review to a second reviewer. Orchestrator synthesizes only accepted findings.