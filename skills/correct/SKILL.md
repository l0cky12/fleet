---
name: correct
description: Use when asked to prevent a recurring mistake in a project.
---

1. Find a real example and a valid case that should still work. Identify why the mistake was possible.
2. Prefer removing the unsafe choice. Otherwise use a narrow type, validation check, lint or regression test. Explain the tradeoff.
3. Ask before changing repo-wide rules or shared tooling. Stay within the requested scope.
4. When edits are authorized, show that the safeguard catches the old mistake and accepts the valid case. Report skipped checks. Avoid adding a rule for a one-off preference.
