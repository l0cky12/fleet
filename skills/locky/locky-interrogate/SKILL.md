---
name: locky-interrogate
description: "Challenge a proposed change and report proven problems."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/interrogate (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Read the stated intent and relevant change. In one read-only pass, challenge the highest-risk assumptions, including retries or shared state when relevant. Check suspected problems with safe tests or probes and merge findings that share a cause. Report the impact, evidence, and smallest fix for each confirmed issue. Mark untested risks as such.
