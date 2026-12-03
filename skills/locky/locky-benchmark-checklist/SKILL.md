---
name: locky-benchmark-checklist
description: "Check whether a before-and-after measurement is worth trusting."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/benchmark-checklist (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Run both versions on the same realistic input and settings. Verify that both did the work and produced a correct result. Count errors and retries. Alternate repeats when drawing a decision from variable results. Report the unit, sample size, spread when measured, and main cost driver. For token tests, report cache usage and include helper runs.
