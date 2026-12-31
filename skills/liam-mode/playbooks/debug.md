# Diagnose or fix a failure

Reproduce the symptom on the affected version. For diagnosis only, stay read-only. Test the smallest difference between plausible causes. Count distinct failed fixes for this symptom across turns. After two, check that the right build ran, state what both attempts ruled out and test a different explanation before patching again. Continue within scope. Recheck the original failure and a neighboring case.

Reproduce it yourself before asking the owner. Land the failing repro before the fix and verify on the same surface; an inconclusive or different-surface result is not a pass. A speculative fix that might help is a hypothesis: revert what it motivated. Run an architecture pass for interface, schema or concurrency changes, and require an independent reviewer for security or data-integrity invariants. Report the decisive failing and passing output.
