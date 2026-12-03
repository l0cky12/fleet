---
name: principle-prove-it-works
description: "Prove the result by checking what the owner will actually use."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/principle-prove-it-works (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Turn the owner's done condition into a direct check. Run the real command or open the real result. Inspect the value, any side effects, and the exit status. Read the real state and exit code before you report success, because cut-off output and your own echo prove nothing. A file timestamp, cached result, or successful compile is insufficient proof of user behavior. When a check fails, suspect the check before the system. A failure only proves something when its content matches what you predicted. Save the check as a script you can rerun when practical. Report the evidence and any gap.
