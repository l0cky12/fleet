---
name: feature
description: "Build a feature in small checked steps with the data shape chosen first."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/poteto-mode, playbook feature (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Trace the part of the app the feature touches. Name the data shape and where state lives before writing logic. If the change touches more than one part, [sketch it](../architect/SKILL.md) and show the owner first.

Split the work into steps that each end in a check, and [prove each one](../principle-sequence-verifiable-units/SKILL.md) before the next. Keep two writers off the same file. Run a helper only if the owner asked. Check the result on the surface the owner will use, and treat an inconclusive run as a fail. If the owner wants a PR, open it with [opening-a-pr](../opening-a-pr/SKILL.md). Report what you built, what you chose and why, and any open decision.
