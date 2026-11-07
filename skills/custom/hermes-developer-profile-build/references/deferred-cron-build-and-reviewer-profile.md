# Deferred (Cron) Profile Build + Read-Only Reviewer Profiles

Session-specific pattern from the `argus` (Code Reviewer) build. Superset of
`build-task-pattern.md` — covers the two things that build didn't.

## A. One-shot cron profile build (deferred/autonomous run)

When the user asks to build a profile via a one-time cron job (rather than an
immediate `hermes --profile hephaestus chat ...` dispatch), the cron job runs
in a **fresh session with no memory of the chat**. Therefore:

- The **entire** grilled spec must be embedded VERBATIM inside the cron
  `prompt`. Do not reference a build-task `.md` by path and expect the cron run
  to pick it up as context.
- The cron prompt is the full self-contained delegation contract: objective,
  profile name/title/description, exact model slugs (default + fallback),
  toolset/mcp list, the 4 review skills, the read-only boundary, the Codex
  invocation + resolved binary path, the escalation/handoff map, SOUL structure
  + word-count target, validation gates, no-secrets rule, report format.

cronjob tool specifics that made it work:
- `action=create`, `name="Build <Profile> — one-shot"`.
- `schedule="2026-08-07T06:12:00"` → ISO UTC timestamp for a one-shot; the OS
  confirms the fire time in UTC, convert to the user's TZ (America/Chicago =
  UTC-5) when displaying/locking the time.
- `deliver="origin"` → result returns to the originating chat.
- `enabled_toolsets=["delegation","terminal","file"]` → minimal toolset keeps
  cron prompt token overhead low.
- `repeat` unset → once.
- The user often answers the fire-time question as a relative span ("in 1
  hour") rather than a clock time — resolve it to an absolute UTC ISO yourself.
- After creating, the grilled decisions live IN the cron prompt; recording them
  to memory/wiki is a bonus, not the source of truth for the run.

### Inference rule — code-reviewer domain profiles
The `argus` spec is the canonical template for a future reviewer/auditor
profile: independent, strictly read-only, Hermes handles lightweight review,
Codex CLI handles deep review.

## B. Read-only Codex deep-review mode (for reviewer profiles)

For an independent reviewer profile (`argus`, or any "never mutate" reviewer),
the Codex invocation is **not** the build-mode call:

```bash
codex exec --sandbox read-only --json "<review prompt>"
```

- `--sandbox read-only` blocks ALL filesystem mutation at the sandbox layer —
  it enforces the reviewer's boundary even if the model would otherwise try to
  edit. This is distinct from `workspace-write` (builds) and
  `danger-full-access` (no sandbox).
- `--json` emits events as JSONL on stdout, machine-parseable for findings.
- Codex is a global npm install, often NOT on a gateway user's `$PATH`. Resolve
  the real binary: `npm root -g` then
  `<npmroot>/@openai/codex/bin/codex.js`, invoke with `node <that path>`.
- Confirm the flags exist before relying on them: `codex exec --help` lists
  `--sandbox read-only` and `--json` (present in 0.146.0).
- The spec must bake in that resolved path so the cron/fresh session can find
  it.

### Code-reviewer skill set (mirror for future reviewer agents)
Argus gets exactly 4 domain skills: `code-review`, `test-review`,
`contract-review`, `concurrency-review` — and adapts techniques from three
external authoritative sources rather than vendoring them verbatim:
- https://github.com/openai/codex-security
- https://github.com/openai/codex/blob/main/.codex/skills/code-review/SKILL.md
- https://github.com/anthropics/claude-code-security-review

Claude Code is disabled initially for a reviewer; it is only added later if a
documented need for an independent third review path appears.

### Handoff / escalation map (reviewer profiles)
- Hand off findings (never fix) to: Vista (frontend), Forge (backend/API/DB),
  Anvil (CI-CD/IaC/deploy) — all real profiles.
- Architecture/contract ambiguity → escalate generically to the orchestrator
  for re-routing. `daedalus` is a *planned* escalation target, not yet built —
  do not build it as a side effect of another profile (needs its own grilling).

## C. Memory-at-capacity handling during grilling
Memory was at 99% (2183/2200). The `memory` tool enforces an atomic batch and
rejects over-limit with all-or-nothing (no partial commit). Strategy that
eventually worked: batch a `remove` (drop the dashboard command line) + a
shortened `replace` (compress "skill eval" line) + an `add`, all in ONE call so
the final char count fits. If still over, either shorten more entries in the
same batch or defer recording to a later turn — the cron prompt (A) already
preserves the decisions, so memory is a bonus.
