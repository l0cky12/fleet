---
name: locky-typescript-best-practices
description: "Keep TypeScript settings and data safe and readable."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/typescript-best-practices (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Use the repo's conventions. Validate external values once where they enter. Use types that reflect real states, settings, and IDs. Avoid assertions that hide missing checks. Keep one source of truth for shared formats. Run the repo's type check and a relevant behavior check. Explain the owner-facing result without requiring the owner to read TypeScript.
