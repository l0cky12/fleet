---
name: principle-sequence-verifiable-units
description: "Finish big work in small blocks that each have proof."
disable-model-invocation: true
---

<!-- Restored from cursor/plugins pstack/skills/principle-sequence-verifiable-units at eb55343 (MIT), (c) 2026 Lauren Tan. -->

# Sequence work into verifiable units

Order work as small units that each end in a state you can check, and do not advance until the current one is green.

In a sweep, migration, or run of similar edits, each unit is a bracket: known-good state, one change, run the check, proceed. Run the per-unit check even when a tool does the edits.

Deliver in the order that proves the work: the failing test first, then the fix. The subtraction before the reshape. The baseline before the treatment. Each commit lands on its own.
