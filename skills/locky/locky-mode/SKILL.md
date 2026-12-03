---
name: locky-mode
description: "Run an everyday Fleet, homelab, docs, or repo task in one pass."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/poteto-mode (MIT), © 2026 Lauren Tan and Michael Denyer. -->

1. State the outcome and one way the owner could tell it worked. Read the applicable Fleet and project rules. Ask for the target host, account, or repo only if the evidence leaves a consequential ambiguity.
2. Keep one agent responsible. Make the smallest change that preserves existing behavior people rely on. Sketch ownership and failure cases first if you change a shared interface. Use a dry run, test account, or copy when the job could affect live systems or other people's data. Confirm authorization before deleting data, rewriting shared history, deploying to production, or sending external messages.
3. Run the check that matches the owner's real use. For a failed fix, test the assumption before trying another patch. When handing off, name the exact file or branch, next action, and remaining risk.
4. Report what changed, the proof, and what needs the owner. Use plain words and link the actual artifact.

Read the matching skill file when its checks would change the work. If a relative link fails, find the skill by name in the installed list.

- Bug with a cheap reproduction. [Write a failing test](../locky-tdd/SKILL.md)
- Shared design change. [Sketch alternatives](../locky-architect/SKILL.md)
- Long or unattended job. [Keep a decision log](../locky-show-me-your-work/SKILL.md)
- Before-and-after claim. [Check the measurement](../locky-benchmark-checklist/SKILL.md)
- Draft for another reader. [Tighten the prose](../locky-unslop/SKILL.md)
