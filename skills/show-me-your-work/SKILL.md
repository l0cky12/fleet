---
name: show-me-your-work
description: "Record the decisions and proof for a long or unattended job."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/show-me-your-work (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Skip this when the size check says small. Otherwise keep one log per job, a TSV with one row per decision. Copy `references/decision-log-template.tsv` from this skill's folder for the header: `ts`, `phase`, `decision`, `why`, `evidence`, `result`. Write cells in plain words ([unslop](../unslop/SKILL.md)). Evidence is a pointer, never prose: a commit, PR link, `file:line`, or test output path.

Add rows with `<this skill's folder>/scripts/log.sh <logfile> <phase> <decision> <why> <evidence> <result>`. It stamps the time, keeps cells on one line, and appends in one write, so parallel agents do not mix rows.

Rows to write:
- First row, phase `size-check`: small, big, or too big, and the skills used. Last row, phase `done`: the "Done means" sentence and `met` or `not met`.
- Phase `start` when a new agent, chat, or babysit wake picks the job up. Name the agent and the rows it did not write. Use `start` for nothing else.
- Each fork chosen, unit finished with its check result, revert with its trigger, and blocker.
- Each failed PR check and each fix push. Two failed fixes in a row means stop patching, explain, and restart from main.
- Each review round, whether [thermos](../thermos/SKILL.md) or an outside reviewer: reviewer model, findings, result. A timeout, error, empty reply, or usage limit is `INCONCLUSIVE`, never approval.

Rules:
- Append only. A wrong call gets a new row that supersedes it.
- No student names, grades, IEP or 504 details, health details, or family contact info in any cell. Use initials or "student A" and point to where the record lives.
- Keep the log at `.audit/<task-slug>.tsv` in the work dir and do not commit it. If `git status` lists it, add it to `.git/info/exclude`.
- Worktree cleanup deletes the log, so at handoff paste its rows into the PR body or final reply.

Before handoff, open each evidence pointer and confirm it resolves and shows what the row claims. Fix a bad row with a new row, never an edit. `column -s$'\t' -t <logfile>` shows the table in a terminal.
