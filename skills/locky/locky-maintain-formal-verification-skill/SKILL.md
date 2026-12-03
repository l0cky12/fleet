---
name: locky-maintain-formal-verification-skill
description: "Check that a saved proof still matches today's code."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/maintain-formal-verification-skill (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Read the saved rule, model, and covered revision. Inspect changed files that the proof represents. Rerun the check and trace any difference to a stale model or a real behavior change. Update the model and revision only where the code warrants it. Report new counterexamples, model limits, and what you reran.
