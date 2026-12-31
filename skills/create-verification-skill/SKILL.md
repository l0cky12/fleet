---
name: create-verification-skill
description: Use when asked to create a reusable project skill for testing real user workflows.
---

1. Inspect project instructions, startup commands, existing tests and skill conventions. Pick a critical user journey.
2. Write a project-local SKILL.md with a specific trigger, prerequisites, safe test data, exact actions, visible success criteria and cleanup. Reuse the existing test runner.
3. Include a negative case that would expose a broken feature. Use isolated fixtures. Avoid real accounts, external messages and production writes.
4. Follow the instructions from a clean start when permitted. Confirm the intended build ran and the checks distinguish success from failure. Fix unclear steps and list anything unverified.
