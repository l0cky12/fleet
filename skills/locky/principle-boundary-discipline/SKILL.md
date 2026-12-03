---
name: principle-boundary-discipline
description: "Check incoming data where it first enters a system."
disable-model-invocation: true
---

<!-- Restored from cursor/plugins pstack/skills/principle-boundary-discipline at eb55343 (MIT), (c) 2026 Lauren Tan. -->

# Boundary Discipline

Validate, narrow types, and handle errors where data crosses a system boundary (CLI args, config files, external APIs, network). Inside, trust the types: no re-validation and no redundant nil checks. Parse raw data into domain types at the boundary, and keep transport and framework types out of the public surface. Business logic lives in pure functions with no framework dependencies. The shell that calls them is thin.

Two tests. Is this data crossing a boundary right now? If not, the validation is redundant. Can this be a pure function the shell just calls? If yes, extract it.
