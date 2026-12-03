---
name: principle-separate-before-serializing-shared-state
description: "Keep concurrent jobs from overwriting each other."
disable-model-invocation: true
---

<!-- Restored from cursor/plugins pstack/skills/principle-separate-before-serializing-shared-state at eb55343 (MIT), (c) 2026 Lauren Tan. -->

# Separate Before Serializing Shared State

When concurrent actors might write the same file, branch, key, or object, first ask whether they need one shared object or are publishing independent facts. Default to giving each actor its own file, key, branch, or state directory, and merge only where the state is read. Two workers writing their own field into one `state.json` is still shared mutation.

Only when one shared write target is a real invariant, serialize access structurally (a lockfile, a single writer, sequential phases, compare-and-swap). Instructions are not concurrency control, and "we need a lock" is a smell to check first.
