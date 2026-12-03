---
name: thermo-nuclear-code-quality-review
description: "Find changes that make a repo harder to maintain."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/thermo-nuclear-code-quality-review (MIT), © 2026 Cursor and Michael Denyer. -->

Review read-only, and only the code the diff adds or changes. Diff against `git merge-base HEAD origin/<base>`, and read untracked files. Follow the connected callers and settings. If the brief gives a reply format, such as the sol-loop one, use it.

Ask first: is there a restructuring that keeps behavior and deletes whole branches, helpers, modes, or layers? Prefer a fix that removes a moving part over one that moves the same complexity somewhere else. Say so when a diff misses that move.

Flag a change when it:
- Adds a special-case branch, flag, or nullable mode to an unrelated flow, or scatters one feature's checks through shared code.
- Duplicates a helper, script, or rule that already exists, or puts logic in the wrong layer.
- Adds a wrapper, pass-through helper, or cast that buys no clarity, or hides a simple data shape behind "magic".
- Muddies a contract with needless optional values, `any`, or loose dict and JSON shapes, where a plain typed shape would do.
- Leaves a multi-step update half-applied if it stops midway, or makes a rerun unsafe. Prefer one atomic step or a safe retry.
- Serializes independent work for no reason.
- Pushes a file past about 1,000 lines. For a skill file, adds tokens that change nothing an agent does, since Locky tracks each skill's token cost.

A finding needs a concrete maintenance cost: the next change that gets harder, the second place a fix must land, or the state a reader must hold in their head. Do not report taste, renames, or formatting. Send a few high-conviction findings, ranked: structural regressions, missed simplifications, branching growth, boundary and type problems, then size. Do not bury them under nits.

Be direct and calm. Say plainly when a change works but leaves the code messier. Do not approve a change only because it works. Block on a clear structural regression, an avoidable duplicate of an existing helper, or a file pushed over the size line, unless the author gives a reason.

Write findings as short prose: the file and evidence, the problem, and the simplest correction. Put long measurements in a file and link it. Do not copy secrets or student data into a finding.
