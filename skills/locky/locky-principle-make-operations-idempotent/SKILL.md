---
name: locky-principle-make-operations-idempotent
description: "Make retries converge on the same result."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/principle-make-operations-idempotent (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Identify what happens if a command runs twice or stops halfway. Use stable IDs, upserts, or checkpoints to finish without duplicate effects. Test a repeat and a partial-run recovery on safe data. State any external action that cannot be safely retried.
