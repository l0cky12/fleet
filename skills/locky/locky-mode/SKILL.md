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

- Bug with a cheap reproduction. [Write a failing test](../tdd/SKILL.md)
- Shared design change. [Sketch alternatives](../architect/SKILL.md)
- Long or unattended job. [Keep a decision log](../show-me-your-work/SKILL.md)
- Before-and-after claim. [Check the measurement](../benchmark-checklist/SKILL.md)
- Draft for another reader. [Tighten the prose](../unslop/SKILL.md)
- Before saying a job is done. [Check the real result](../principle-prove-it-works/SKILL.md)
- Failure or a fault that keeps coming back. [Fix the first wrong state](../principle-fix-root-causes/SKILL.md)
- Writing or judging a test. [Test what callers can see](../principle-test-behavior-not-implementation/SKILL.md)
- Script, install, or job that may rerun or stop halfway. [Make retries safe](../principle-make-operations-idempotent/SKILL.md)
- Several agents or jobs writing the same files. [Keep their writes apart](../principle-separate-before-serializing-shared-state/SKILL.md)
- Large change in several steps or PRs. [Prove each step](../principle-sequence-verifiable-units/SKILL.md)
- Same correction keeps coming back. [Turn it into a check](../principle-encode-lessons-in-structure/SKILL.md)
- Unsure whether to ask or keep going. [Keep moving safely](../principle-never-block-on-the-human/SKILL.md)
- New requirement for an existing design. [Fit it into one design](../principle-redesign-from-first-principles/SKILL.md)
- Reading a measured number. [Explain the number](../principle-explain-the-number/SKILL.md)
- Two fixes failed the same check. [Test the shared assumption](../principle-attack-the-premise/SKILL.md)
- Adding to a flow with dead or redundant parts. [Remove first](../principle-subtract-before-you-add/SKILL.md)
- Choosing between options the owner will use. [Pick the easiest to use](../principle-experience-first/SKILL.md)
- Script or service that takes outside input. [Check input at the door](../principle-boundary-discipline/SKILL.md)
