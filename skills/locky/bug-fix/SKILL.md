---
name: bug-fix
description: "Fix a bug from evidence: reproduce it, find the first wrong state, fix only that."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/poteto-mode, playbook bug-fix (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Reproduce the bug yourself on a copy or test account, on the surface the owner uses. Rule out causes one at a time with evidence until one survives, using [why](../why/SKILL.md) for history. Ship only what the evidence justifies. A guard that "might help" is a guess, so revert what a refuted guess added.

If the fix crosses a function boundary, [sketch it first](../architect/SKILL.md). Commit the failing check before the fix when it is cheap, as in [tdd](../tdd/SKILL.md). Rerun the original repro. A wrong-surface or inconclusive run is not a pass. If the owner wants a PR, open it with [opening-a-pr](../opening-a-pr/SKILL.md). Report what was broken, the root cause, the fix, and the failing then passing output.
