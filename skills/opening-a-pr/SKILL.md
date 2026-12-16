---
name: opening-a-pr
description: "Open a pull request with a short description a reviewer can check."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/poteto-mode, playbook opening-a-pr and worker.md (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Use the branch and base the owner named. For new work, branch off main. Keep unrelated changes out. Read the diff before committing, and run `pstack:deslop` on it if you have that skill.

Title: `type(scope): subject`. Body: under 40 lines, with these `##` headings in order, dropping empty ones: `Why` (open with the goal), `What changed`, `Scope`, `Tradeoffs` (only rejected options a reviewer would ask about), `Blast Radius`, `Verification`. Put long logs and tables in a file or PR comment and link them.

Open the PR ready for review unless the owner asked for a draft. Stack a follow-up on the earlier branch when it depends on that work. Then follow the PR rule in the global rules: watch it with `watch_pull_request`, or run `gh pr checks <number> --watch` outside T3 Code. The format applies to PRs made with this skill. A repo's own `AGENTS.md` wins elsewhere.
