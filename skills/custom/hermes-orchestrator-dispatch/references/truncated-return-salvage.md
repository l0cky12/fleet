# Salvaging truncated subagent returns

When a delegation returns TRUNCATED (iteration cap, cut-off summary) or its conclusion looks shaky, do NOT re-dispatch blind and do NOT trust the summary alone. Mine what the subagent already produced first:

- Live transcript: `/home/liam/.hermes/cache/delegation/live/<deleg_id>/task-0.log` — full tool trace, commands run, URLs fetched.
- Scratch files the subagent saved under `/home/liam/.hermes/cache/scratch/` — downloaded docs, sample XMLs, results. These survive even when the final summary is truncated.
- Re-derive the conclusion from those artifacts. A subagent's stated root cause can be flat wrong (real case: it hedged that a hand-typed publisher string was probably invalid; the downloaded evidence proved the string was valid and the real cause was a missing second cert rule). The evidence is worth more than the summary line.
- Only re-dispatch for the residual gap the artifacts cannot answer — and carry the salvaged findings forward as accepted facts.

Known trap: a subagent that hit its iteration cap still writes intermediate source files into its scratch workspace; check `(Get-ChildItem /home/liam/.hermes/cache/scratch -Recurse -File | Sort-Object LastWriteTime -Descending | Select -First 20)` by recency when the summary is unusable.