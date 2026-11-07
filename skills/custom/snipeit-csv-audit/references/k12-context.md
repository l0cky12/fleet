# K-12 context: environment and device rulings

## Environment

- Production Snipe-IT: `https://inv.nomma.tech` (admin UI).
- Sandbox Snipe-IT: Snipe-IT CT146 at `192.168.1.138:8080` on Proxmox host
  `192.168.1.123`. Dry-run and spot-check changes there BEFORE applying to prod
  (credential locations in memory; demo account admin/password).
- Sandbox-first applies to any apply-phase change: dry-run on sandbox →
  spot-check ~10 records → user approval → apply to prod.

## Chromebook checkout ruling (Liam's policy)

- G6 / G7 / 3400 Chromebooks may stay in their cart with NO recorded checkout —
  that is intentional for those old models; do not flag them as violations in
  follow-up passes.
- Dell Chromebook 3445s are NEW stock: they must be checked out to a
  user/cart/location like every other deployed asset. They were NOT part of the
  old-model exception.
- Chromebook 3110s are the bulk of any checkout backlog.
- Store user rulings verbatim in `supplement.md` and validate them with the
  near-miss reporting pattern (see SKILL.md Follow-up pass section).

## Status label types

- Labels like "Ready to Deploy" and "Deployed" carry type **Deployable**.
- A "Missing Asset"-style label carries type **Pending**.
- The "(deployed)"-style behavior visible in exports traces to the label's
  type metadata, not the asset's assigned user. Check the Status Labels admin
  page before bulk-editing statuses; the per-asset export text alone does not
  settle whether a fix is global or per-asset.

## Artifacts convention

- Numbered worklist CSVs go in `/home/liam/Projects/snipeit-cleanup/`;
  scaffold any cleanup project with the prometheus planner if no repo exists.
- Copy the raw export CSV into that dir before analysis.
- When the user asks to add a follow-up batch to his task list, route to
  Google Tasks 🟡 Important + Not Urgent (see google-tasks skill).