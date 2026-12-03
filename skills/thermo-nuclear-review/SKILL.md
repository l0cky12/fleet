---
name: thermo-nuclear-review
description: "Review a branch for correctness, breakage, and defensive security issues."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/thermo-nuclear-review (MIT), © 2026 Cursor and Michael Denyer. -->

Review read-only. Report only problems in code the diff adds or changes. Diff against `git merge-base HEAD origin/<base>`, and read untracked files too. Do not report old problems in untouched code. If the brief gives a reply format, such as the sol-loop one, use it.

Trace each changed behavior through its callers, tests, scripts, and settings until you can state the failure end to end. Do not report a guess. Never write "this breaks unless the other side handles it" when you can open the other side and check.

Check:
- Broken behavior elsewhere: callers, shared files, installers, and anything another repo or machine reads.
- Owner impact: the way the owner runs, installs, or schedules the thing. That means setting and env names, secret locations, ports, units and cron entries, install links, and hosts reached over the tailnet.
- Disabled stays disabled: an explicit-only skill (`disable-model-invocation: true`, `allow_implicit_invocation: false`), a flag, or an internal-only path that a change turns on.
- Defensive security: input checks, permissions, secrets in code, logs, or output, and recovery after a half-finished run.
- Student data: records, names, or contact info written to logs, emails, exports, or places outside district systems.

Skip a breakage the change intends and keeps small, such as retiring a script. Report it if the author may not see the full effect, such as deleting data, or if the change looks malicious.

Rate honestly. Call a finding `blocker` only when the intended case is wrong, `should` for a real bug callers will hit, and `nit` for the rest. An inflated rating costs the owner's trust.

Each finding has an id, severity, `file:line`, the claim with its evidence, the user impact, and the smallest fix. List open questions as gaps.

Read the PR discussion only after your own pass, with `gh` or T3's PR tools. Check each bot or reviewer claim against the diff, add the valid ones you missed, and say which came from someone else. Never put a secret or student data in a finding. If a finding suggests student records were exposed, or raises a safety or legal question, tell the owner to follow NOMMA's standard reporting procedure and do not draft the report.
