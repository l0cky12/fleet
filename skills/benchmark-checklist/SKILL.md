---
name: benchmark-checklist
description: Use when asked to benchmark a change or verify a performance claim.
---

1. Define the decision, metric, workload and improvement that matters before measuring.
2. Compare baseline and candidate under matching conditions. Record versions, cache state, warmup and concurrency. Confirm both complete the same work with correct results.
3. Alternate repeated runs when allowed. Count errors and timeouts. Report sample size, median, spread and absolute values alongside the percentage.
4. If variation obscures the difference, call it inconclusive. Check a profile or counters before naming the bottleneck. Distinguish measured gains from estimates.
