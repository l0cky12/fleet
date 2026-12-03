---
name: locky-principle-model-the-domain
description: "Make the code reflect the real rules and states of the job."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/principle-model-the-domain (MIT), © 2026 Lauren Tan and Michael Denyer. -->

List the states the owner or system can observe, such as queued, printing, and printed. Make one structure own the allowed changes. Reuse that structure wherever the rule matters. Check realistic transitions and one invalid case.
