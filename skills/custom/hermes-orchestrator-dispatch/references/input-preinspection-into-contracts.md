# Pre-inspect input artifacts before writing the delegation contract

For data/file-analysis tasks, the orchestrator inspects the input artifact itself
before dispatching — READ-ONLY: headers, row count, encoding, duplicate column
names, quoted-field quirks — and puts the verified shape into the contract.

Why: a specialist that starts from a mangled or re-guessed schema produces wrong
findings the orchestrator cannot detect without its own recompute, and making the
specialist rediscover the input's structure burns a round-trip.

## Checklist to fold into the contract's context block

- Exact header names as they appear (never assumed; state them back).
- Duplicate/repeated column names and how they were disambiguated positionally
  (e.g. `Address#2` for the second Address block) — naive pandas reads mangle
  repeated headers silently.
- Physical line count ≠ parsed record count: quoted CSV fields can contain
  commas/newlines; tell the specialist to report the parsed-record count,
  not `wc -l`.
- Known data shapes (e.g. status labels formatted `Label (meta-type)`, uppercase
  usernames, mostly-empty columns) so the specialist doesn't invent semantics.
- Environment quirks that would stall the specialist (e.g. a terminal wrapper
  intercepting bare command names — absolute binary paths still work).

## Pitfall

Never trust a naive library read of an export file as the schema. The orchestrator's
five-minute header inspection (read_file first lines) is what made the contract
self-contained; skip it and the specialist silently corrupts the analysis.
