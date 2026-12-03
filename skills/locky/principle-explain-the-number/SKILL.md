---
name: principle-explain-the-number
description: "Find out what a measured number actually reflects."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/principle-explain-the-number (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Before you run, write what the number is meant to count and the result that would change your decision. Check that the work ran, the result is correct, and both runs used comparable conditions. Ask why it is not double: name the limiting resource or code path from a profile or counters taken during the run, because a guess from reading the code is not a limiter. Look for caching, failures, skipped work, or noise that changes the meaning, and rule out each with evidence. If the run-to-run spread is larger than the effect, there is no result yet. Give the unit, sample size, spread, and the limit on the claim. For a before-and-after claim, also use [benchmark-checklist](../benchmark-checklist/SKILL.md).
