# Claim-table validation reference

Use this when validating a structured, review-first note after writing.

## Scope checks to the table

Claim IDs and verdicts may be repeated in source entries, unresolved-item prose, and the unverifiable register. Global regular expressions can therefore report false counts. Isolate the claim-table section first:

```python
from pathlib import Path
import re

text = Path(note_path).read_text(encoding="utf-8")
section = text.split("## Claim-Level Fact-Checking\n", 1)[1]
section = section.split("\n## ", 1)[0]
rows = re.findall(r"^\\| (C(?:0[1-9]|1[0-9]|2[0-4])) \\|.*$", section, re.M)
assert rows == [f"C{i:02d}" for i in range(1, 25)]
```

Then extract verdicts from the same isolated section and compare the `Unverifiable` IDs against the separate register. Do not count IDs in the source ledger as claim-table rows.

## Required integrity checks

- Exactly C01-C24 in the claim table, in order unless the approved draft specifies otherwise.
- Every claim row has exactly one permitted verdict: `Supported`, `Partly supported`, `Misleading`, `Unsupported`, or `Unverifiable`.
- The separate unverifiable register matches the table exactly—no missing or extra IDs.
- Run the validation script itself to completion. If a regex or script errors, diagnose and rerun the corrected check; do not report the partial output as validation.
- Keep validation output outside the Markdown note.
