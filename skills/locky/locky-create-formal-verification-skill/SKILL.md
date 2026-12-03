---
name: locky-create-formal-verification-skill
description: "Build a repeatable check for a rule that must always hold."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/create-formal-verification-skill (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Pick one costly failure, such as printing a job twice after a restart. Write the rule in everyday words. Use a suitable model checker or proof tool to model the real transitions. Map each transition to its source and prove the check catches a broken example. Save a project skill with one run command, covered files, bounds, and the verified revision.
