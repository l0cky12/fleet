---
name: locky-correct
description: "Stop an agent mistake from recurring."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/correct (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Find a real example of the repeated mistake and trace where it started. Prefer removing the trap. If it needs a rule, put the smallest check where the mistake is made and give an error that says how to fix it. Prove the old mistake fails that check and the correct path passes.
