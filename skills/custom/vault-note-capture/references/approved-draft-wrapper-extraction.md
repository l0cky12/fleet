# Approved Draft Wrapper Extraction

Use this when a user authorizes writing a draft embedded inside a delegation summary.

## Boundary recipe

- Find the exact top-level marker `  draft: |`.
- From the following lines, skip wrapper blank lines until the first line whose content begins with Markdown frontmatter (`    ---`).
- Find the next line whose content is a top-level deliverable key such as `claim_table: |`.
- Extract only the lines between those boundaries.
- Remove exactly four leading spaces from each extracted line. Do not strip other whitespace or normalize line endings.

## Deterministic checks

Before writing, require:

- Extracted text starts with `---`.
- A closing frontmatter delimiter exists.
- Extracted text contains the expected title/source markers when supplied by the user.
- No wrapper keys (`claim_table`, `supporting_lists`, `evidence`, `validation`, `risks`, `unresolved_items`) appear as top-level content.

After writing:

- Compare `destination.read_bytes()` with the extracted bytes.
- Re-read the destination.
- Report absolute path, byte size, line count, command/check results, and discrepancies.

## Common failure

The blank line immediately after `draft: |` is not part of the draft. Starting extraction there can produce a leading blank line and cause frontmatter validation to fail. Conversely, stopping at end-of-file copies the delegation wrapper into the vault. Use the first indented frontmatter delimiter and the next top-level wrapper key as hard boundaries.
