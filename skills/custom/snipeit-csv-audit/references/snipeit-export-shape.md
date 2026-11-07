# Snipe-IT Custom Assets Report — Export Shape Reference

Verified facts about the Snipe-IT "custom assets report (all fields)" CSV export
that this audit consumes. Inspect the actual file each run — this is the known
shape, not a substitute for header inspection.

## Header shape

- Headers repeat. A naive pandas read mangles them (`Address.1`, duplicate `Notes`,
  etc.). Handle headers explicitly: rename duplicates positionally (e.g. `Address#2`,
  `URL#2`) and keep a stable mapping; cite position in evidence when it matters.
  Repeated groups in this export:
  - Location block + Default-Location block both carry Address/City/State/Country/Zip
  - `Notes` appears twice (asset notes + user notes)
  - `Type` appears twice (checkout type + user type)
  - `URL` appears twice (asset URL + user profile URL)
- `Asset Name` is mostly empty in this export — do not rely on it for identification.
- Usernames are UPPERCASE full names; emails are `@nomma.net` with a `cadet...` prefix
  for students. That pattern is heuristics territory, never a confirmed fact.

## Parse rules

- Physical line count ≠ record count: quoted fields can contain commas/newlines.
  Report the parsed-record count from the csv module/pandas, never `wc -l`.
- The first header cell carries a UTF-8 BOM: plain `utf-8` then yields `\ufeffID`
  and `KeyError: 'ID'`. Open with `encoding='utf-8-sig'` (or strip the BOM).
- Do NOT use `csv.DictReader` on this export: duplicate headers make dict keys
  collide (later values silently overwrite earlier). Use positional `csv.reader`
  + `hdr.index(name)` or a `setdefault` first-occurrence map, and index columns
  by position when a name repeats.
- Don't build a generator over a reader after its file handle closed — materialize
  rows (`list(rdr)`) before any reuse in the same script.
- Report any record that fails to parse with its line number and why.

## Review CSV schema (one file per finding category)

Columns, machine-ready for a later approve-then-apply phase:

    asset_tag, serial, model, status, assigned_user, location, reason, evidence, suggested_action

- `evidence` = concrete field:value pairs from the source row
  (e.g. `Serial: '' | Status: 'Deployed (deployed)' | Username: ''`).
- Duplicate groups: one row per asset in each group plus a `group_id` you assign;
  `suggested_action` states keep/drop per asset. Extra columns beyond the nine are
  allowed (e.g. source `ID`).

## Standard file set in the project dir

- `01-duplicate-serials.csv`, `01b-asset-tag-collisions.csv`,
  `02-missing-serials.csv`, `03-stale-assignments.csv`,
  `04-naming-inconsistencies.csv`, `05-missing-purchase-warranty.csv`,
  `06-status-anomalies.csv`
- `baseline.md` (verified row count, exact headers, parse issues, per-category counts,
  rows with zero issues, fields too incomplete to analyze)
- `verification-log.md` (primary + independent recomputation for every headline count,
  ≥3 manual spot checks per category, explicit uncertainty labels)
- `counts.json` (machine-readable counts that must reconcile exactly with the review
  CSV row counts before delivery)

## Status label gotcha

Snipe-IT status text is `Label (meta-type)` — e.g. `Ready to Deploy (deployable)`,
`Deployed (deployed)`, `Ready to Deploy (deployed)` also occurs. Compare the label
AND the meta-type separately; label-vs-meta mismatch is itself an anomaly class.
