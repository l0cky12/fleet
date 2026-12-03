---
name: locky-maintain-verification-skill
description: "Check that saved test recipes still work on the real app or service."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/maintain-verification-skill (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Compare the current features to the saved recipes. In one safe session, run the normal steps for each affected feature, or every feature when asked for a full audit. Distinguish a stale recipe from a real break. Fix verified recipe drift and rerun it. Report coverage, gaps, and evidence.
