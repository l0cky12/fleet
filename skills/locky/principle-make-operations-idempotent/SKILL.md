---
name: principle-make-operations-idempotent
description: "Make retries converge on the same result."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/principle-make-operations-idempotent (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Identify what happens if a command runs twice or stops halfway. Read what actually exists, compare it to the goal, and do only the difference. Use stable IDs or upserts to avoid duplicate effects. Anything a run leaves behind, such as a lock, temp file, or half-written record, must look stale to the next run. Write to a temporary file, then rename it into place. Test a repeat and a partial-run recovery on safe data. State any external action that cannot be safely retried.
