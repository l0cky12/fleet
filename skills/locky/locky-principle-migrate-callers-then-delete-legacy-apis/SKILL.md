---
name: locky-principle-migrate-callers-then-delete-legacy-apis
description: "Move all known users to the new interface before removing the old one."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/principle-migrate-callers-then-delete-legacy-apis (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Find every caller of the old interface. Move and check them in the same change if you own them all. Remove the old path only after confirming who still uses it. Report outside callers or rollout requirements before deleting a public interface.
