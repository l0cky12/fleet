# SOUL.md swap and runtime injection (verified 2026-08-29, Hermes source)

## Runtime mechanism

- Hermes injects a profile's `<profile-root>/SOUL.md` into the system prompt. The orchestrator profile's copy is the 322-line "Hermes Orchestrator" document — user-authored, not the shipped default.
- Verified in `hermes_cli/config.py:917-933` (`_ensure_default_soul_md`): on startup Hermes seeds `DEFAULT_SOUL_MD` only when SOUL.md is missing or matches the legacy comment-only scaffold. **"A SOUL.md the user actually customized is never touched"** — so upstream upgrades will not clobber a user-authored SOUL.md.

## Swap procedure (user performs; orchestrator gives copy/paste steps per user preference)

```bash
cp ~/.hermes/profiles/<name>/SOUL.md ~/.hermes/profiles/<name>/SOUL.md.bak-$(date +%Y%m%d)
nano ~/.hermes/profiles/<name>/SOUL.md.new      # stage replacement
cp ~/.hermes/profiles/<name>/SOUL.md.new ~/.hermes/profiles/<name>/SOUL.md
head -5 ~/.hermes/profiles/<name>/SOUL.md       # verify content landed
```

- Takes effect on the **next conversation only**. Prompt caching is a hard invariant: the system prompt is byte-frozen for a conversation's life, so the active session never picks up the change. No gateway/desktop restart required.
- Rollback = restore the `.bak` file + open a new chat.

## How the mechanism was located (reusable discovery path)

1. `grep -rn "SOUL" <hermes-source>/hermes_cli/ -l` — the source checkout lives at `~/.hermes/hermes-agent/` (launcher wrapper at `~/.hermes/profiles/<profile>/home/.local/bin/hermes` execs `~/.hermes/hermes-agent/venv/bin/hermes`).
2. `hermes_cli/config.py` holds the seeding logic; `hermes_cli/main.py` shows SOUL.md injection alongside AGENTS.md/.cursorrules rules (`--ignore-rules` flag exists).
3. There is no `soul` key in `config.yaml` — the file is picked up by filesystem convention, not config.

## SOUL.md review workflow (orchestrator comparison case, 2026-08-29)

When asked to compare a candidate SOUL.md against the installed one:

- Both files are long; read both in full before judging. Line/char counts from `read_file` are the receipts.
- Adjudicate claims against a written review trail (session history) — e.g. previously flagged defects (runtime/capability mismatch, missing partial-result handling, vague approval semantics) can be checked for "did the new draft actually fix them" with exact section citations.
- Flag what the candidate **deletes** as well as adds: operational blocks (wiki routing, per-profile constraints like read-only calendar / draft-only email) are load-bearing even when a rewrite "improves" structure.
- Recommend base-adoption plus a named fix list rather than wholesale accept/reject.