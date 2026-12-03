---
name: principle-migrate-callers-then-delete-legacy-apis
description: "Move all known users to the new interface before removing the old one."
disable-model-invocation: true
---

<!-- Restored from cursor/plugins pstack/skills/principle-migrate-callers-then-delete-legacy-apis at eb55343 (MIT), (c) 2026 Lauren Tan. -->

# Migrate Callers Then Delete Legacy APIs

- Update tests to assert the new contract, and delete tests that only protect pre-refactor implementation details

**When this applies:**
- No external users depend on backward compatibility
- The project can absorb coordinated breaking changes
- The new API is part of a simplification or refactor initiative
