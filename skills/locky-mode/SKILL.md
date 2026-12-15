---
name: locky-mode
description: "Run an everyday software engineering task in one pass: plan, change, check, review, and ship."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/poteto-mode (MIT), © 2026 Lauren Tan and Michael Denyer. -->

1. State the goal and the smallest change that meets it in one line, then one way the owner could tell it worked. Read the applicable Fleet and project rules, including the repo's `AGENTS.md`. Ask for the target repo, branch, environment, or account only if the evidence leaves a consequential ambiguity.
2. Keep one agent responsible. Pick the data shape and where state lives before writing logic. Make the smallest change that preserves existing behavior people rely on. If trying it on a copy would settle a choice, try it instead of asking. Sketch ownership and failure cases first if you change a shared interface. Use a dry run, test account, or copy when the job could affect live systems or other people's data. Confirm authorization before deleting data, rewriting shared history, deploying to production, or sending external messages.
3. Run the check that matches the owner's real use. For a failed fix, test the assumption before trying another patch.
4. Before asking for review, run deslop, then thermos for breakage and maintenance cost. Fix what it finds, or say what you left and why. A review that times out, errors, or comes back empty is a gap, not approval.
5. Report what changed, the proof, and what needs the owner. Use plain words and link the actual artifact. Open handoffs and PR descriptions with the goal. A handoff names the exact file or branch, the next action, and the remaining risk.

If a request or an approach does not earn its place, say no and why. Agreement is not the default.

Read the matching skill file when its checks would change the work. If a relative link fails, find the skill by name in the installed list.

Plan

Build and fix
- Adding a feature. [Build it in checked steps](../feature/SKILL.md)
- Fixing a bug. [Fix it from evidence](../bug-fix/SKILL.md)

Frontend
- Any page, screen, or component. `impeccable` leads the design. Use `ui-ux-pro-max` only to look up a palette, font pair, or UX rule that Impeccable left open. The project's DESIGN.md wins a conflict.
- New dialog, toast, drawer, or chart dependency. `pick-ui-library` first.
- Motion. `animate` for one element, `choreograph` for several, `gestures` for drag or swipe, then `review-animations`.
- Hover, press, popover, or tooltip feel. `emil-design-eng`.
- Before saying UI work is done. Run `break-ui`, then look at the rendered page at phone and desktop widths.
- Owner corrected the design. Run `learn-taste` before the session ends.

Check

Review and ship
- Before committing. [Clean up noisy edits](../deslop/SKILL.md)
- Reviewing a branch or PR. [Check breakage and upkeep](../thermos/SKILL.md)
- Making a PR easy to read and verify. [Show the review path](../make-pr-easy-to-review/SKILL.md)
- Opening a pull request. [Write a short description](../opening-a-pr/SKILL.md)
- Draft for another reader. [Tighten the prose](../unslop/SKILL.md)
- Open review comments. [Turn them into an action list](../get-pr-comments/SKILL.md)
- Failing pull request check. [Fix the check](../fix-ci/SKILL.md)
- Conflicting branch edits. [Reconcile and verify](../fix-merge-conflicts/SKILL.md)
- Following a pull request to done. [Watch checks and reviews](../babysit/SKILL.md)
