---
name: principle-laziness-protocol
description: "Prefer the smallest change that solves the whole problem."
disable-model-invocation: true
---

<!-- Restored from cursor/plugins pstack/skills/principle-laziness-protocol at eb55343 (MIT), (c) 2026 Lauren Tan. -->

# Laziness Protocol

- **Consolidate decisions.** Do not repeat the same choice in several places. Put it behind one source of truth and pass the result as a simple flag.
- **Minimize the diff.** Make the smallest change that solves the problem. Fewer lines beat "elegant" boilerplate.
