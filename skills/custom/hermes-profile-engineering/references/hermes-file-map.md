# Hermes profile file map (verified 2026-08-29 against official docs, /docs/user-guide/which-file-does-what)

| File | Holds | Who writes it | Lives in |
|---|---|---|---|
| SOUL.md | Agent identity: personality, tone, style | User (seeded by Hermes; never overwritten by upgrades) | Profile root (`~/.hermes/profiles/<name>/SOUL.md`), injected at session start |
| USER.md | User profile: name, role, preferences | Agent via `memory` tool | `memories/` under profile; frozen snapshot at session start |
| MEMORY.md | Agent's learned notes: env facts, quirks | Agent via `memory` tool | `memories/` under profile; frozen snapshot at session start |
| AGENTS.md | Project instructions: commands, ports, paths | User, per repo | Project working directory (+ nested copies); NOT the profile root |
| .hermes.md | Project instructions, Hermes-specific, highest priority | User | Project dir; priority chain `.hermes.md` → `AGENTS.md` → `CLAUDE.md` → `.cursorrules` |

Key facts for profile work:

- There is NO IDENTITY.md. Do not invent extra root-level .md files in a profile — Hermes does not read them.
- Minimum authored profile set: `config.yaml` (model/toolsets) + short SOUL.md. `skills/` and `.env` only when the role needs distinct skills or credentials.
- USER.md / MEMORY.md are agent-written memory, not user-authored documents; do not hand-edit them for the user.
- Memory edits only take effect in NEW sessions (snapshot at session start).
- AGENTS.md belongs in project repos, shared by all profiles working there — never in the profile root.
