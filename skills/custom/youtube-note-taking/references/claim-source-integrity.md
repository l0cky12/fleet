# Claim-Source Integrity Reference

Use this record for every externally verifiable claim in a research-grade YouTube note.

## Minimum evidence record

```markdown
### S01 — [Exact source title]
- Organization/author:
- Publication or update date:
- Stable direct URL:
- Access date:
- Claim IDs supported/qualified/contradicted:
- Relevant passage, finding, table, or section:
- Scope and limitation:
```

## Quality rules

1. A homepage, search result, generic source family, or organization label is not a claim-level citation.
2. Open the direct source and inspect the relevant passage before assigning a verdict.
3. Record the exact claim IDs the source supports, qualifies, or contradicts.
4. If a government or primary source returns 403, 404, redirect loops, or an unpopulated page, do not silently treat it as consulted evidence. Find a stable mirror or mark the claim `Unverifiable`.
5. Do not invent document URLs from a predictable URL pattern. Preserve the URL actually retrieved.
6. A source can support the historical core of a claim while failing to support its exact number, causal interpretation, scope, or current status; narrow the claim or use `Partly supported`.
7. Keep the claim table's source references synchronized with this evidence bank.
8. The complete `Unverifiable` register must contain exactly every claim-table row labeled `Unverifiable`, with no extras or omissions.

## Verdict discipline

- `Supported`: the direct source substantially supports the claim as stated.
- `Partly supported`: the source supports a narrower version or important qualification is required.
- `Misleading`: technically true material is presented in a materially distorted way.
- `Unsupported`: reliable evidence does not support the claim or contradicts it.
- `Unverifiable`: accessible reliable evidence cannot establish or refute the claim.

Do not use `Supported` as a placeholder for “plausible,” “consistent with general knowledge,” or “the source probably exists.”