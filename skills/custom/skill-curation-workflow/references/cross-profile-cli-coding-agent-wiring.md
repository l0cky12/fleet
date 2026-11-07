# Cross-profile CLI coding-agent wiring (Claude Code on Hermes profiles)

Verified recipe (2026-08) for making an external CLI coding agent — `claude`
(Claude Code) — usable from coding-agent Hermes profiles whose homes are
sandboxed per profile. Applies the same way to any shared CLI binary + auth
that must work across `/home/liam/.hermes/profiles/<profile>/home`.

## Why this is needed

A Hermes profile runs with its own isolated HOME at
`/home/liam/.hermes/profiles/<profile>/home`. That means:

- A profile can have the `claude-code` **skill** installed yet still be unable
  to invoke `claude` — the binary is not on the profile's PATH and there is no
  auth in its home. Skill presence ≠ usable tool. Always check binary + auth,
  not just the skill.
- Claude's Team OAuth is **not** at `~/.claude/.credentials.json`. On this
  setup it lives in `~/.claude.json` (the ~31KB home-root config), plus the
  `~/.claude/` directory. Confirmed via `claude auth status`.

## Verify before touching anything

```bash
# binary path + version
command -v claude   # -> /home/liam/.local/bin/claude -> /home/liam/.local/share/claude/versions/<ver>
# auth under a profile's sandboxed HOME (the real test)
HOME=/home/liam/.hermes/profiles/forge/home claude auth status --text   # expect: Email: ldecareaux@nomma.net
HOME=/home/liam/.hermes/profiles/forge/home claude -p 'Reply with exactly: OK' --max-turns 1
```

## Recipe (per profile)

```bash
ORCH=/home/liam/.hermes/profiles/orchestrator/home
H=/home/liam/.hermes/profiles/<profile>/home
mkdir -p "$H/.local/bin"
ln -sfn /home/liam/.local/bin/claude "$H/.local/bin/claude"   # binary on profile PATH
ln -sfn "$ORCH/.claude.json" "$H/.claude.json"                # shared Team OAuth
ln -sfn "$ORCH/.claude" "$H/.claude"                          # shared sessions/plugins
```

Then verify per profile:
```bash
HOME="$H" claude auth status --text | grep Email:
HOME="$H" claude -p 'Reply with exactly: OK' --max-turns 1
hermes --profile <profile> skills list --enabled-only | grep -i claude
```

## Skill install onto a coaching profile

Copy a SKILL.md directory into the profile's skills tree:
```bash
cp -r <src>/claude-code /home/liam/.hermes/profiles/<profile>/skills/claude-code
cp -r <src>/creative/claude-design /home/liam/.hermes/profiles/<profile>/skills/claude-design
```
Source copies found on disk: `orchestrator/skills/autonomous-ai-agents/claude-code/`,
`work-email-manager/skills/creative/claude-design/`. Confirm registration with
`hermes --profile <p> skills list --enabled-only`.

## Pitfalls / decisions

- **Shared auth = no per-profile isolation.** Symlinking `.claude.json` /
  `.claude` means writes from any profile land in the orchestrator's copy. Fine
  for a single user / one team login; revisit only if you ever want separate
  logins per profile.
- **Scope first.** Ask the user *which* profiles are "the coding profiles" and
  *where* design skills (e.g. `claude-design`) should go — don't assume all
  coding agents need a design skill. Common resolution: all coding agents get
  the base CLI + skill; design skills go to the frontend/UI profile only.
- **One profile can stay Codex-primary** (e.g. argus reviewer) while still
  gaining `claude` availability — wiring the binary doesn't change routing
  priorities in a profile's SOUL.
