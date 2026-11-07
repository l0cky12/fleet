# Hermes SOUL.md / Profile Mechanics — verified official facts (2026-08-30)

All facts below verified against official Hermes docs / NousResearch/hermes-agent main branch.
Use these when designing SOUL.md files or specialist profiles; do not cite community examples as authority.

## SOUL.md mechanics (official)
- SOUL.md is the agent's **primary identity**, injected verbatim as slot #1 of the system prompt, replacing the built-in default identity. Source: https://hermes-agent.nousresearch.com/docs/user-guide/features/personality
- Lives at `$HERMES_HOME/SOUL.md` only (per-profile: `~/.hermes/profiles/<name>/SOUL.md`). Hermes never reads SOUL.md from the working directory. Seeded automatically if missing; never overwritten; empty file falls back to built-in default identity.
- Content passes prompt-injection scanning and truncation before injection; no wrapper language is added.
- SOUL.md = identity, tone, communication defaults, how the agent handles uncertainty/ambiguity. NOT for: file paths, repo conventions, commands, ports, project workflow — those go in AGENTS.md.
- Rule: "if it should follow you everywhere, put it in SOUL.md; if it belongs to a project, put it in AGENTS.md." Source: https://hermes-agent.nousresearch.com/docs/guides/use-soul-with-hermes
- A strong SOUL.md is stable, broadly applicable, specific in voice, not overloaded. A weak one is project-specific, contradictory, micro-managing response shape, or generic filler ("be helpful").
- `/personality` is a session-level overlay; SOUL.md is the durable baseline. Custom personalities go under `agent.personalities` in config.yaml and never touch `agent.system_prompt`.
- Suggested structure: `# Identity / # Style / # Avoid / # Defaults`.
- Best workflow: seed -> trim -> add 4-8 voice lines -> iterate in conversation.

## Profiles (official)
- A profile = separate Hermes home dir with its own config.yaml, .env, SOUL.md, memories, sessions, skills, cron, gateway state. Source: https://hermes-agent.nousresearch.com/docs/user-guide/profiles
- `hermes profile create <name> [--description "<role>"] [--no-skills] [--clone-from <src>]`; the profile name becomes a CLI alias; `-p <name>` targets any command.
- `HERMES_HOME` is the profile boundary; `HOME` stays the OS user home; `terminal.cwd` controls tool working directory; `terminal.home_mode: profile` for strict CLI identity isolation.
- User-modified skills are never overwritten by `hermes update`.

## Skills (official)
- Skills = on-demand procedural knowledge, progressive disclosure (skills_list -> skill_view -> skill_view(file_path)), live in `~/.hermes/skills/` per profile. Source: https://hermes-agent.nousresearch.com/docs/user-guide/features/skills
- SKILL.md YAML frontmatter: name, description (<=60 chars house standard), version, optional `platforms` ([windows]/[macos]/[linux]), metadata.hermes tags/category/requires_toolsets.
- Body sections: When to Use / Procedure / Pitfalls / Verification.
- Procedural how-to belongs in skills; durable identity/voice belongs in SOUL.md.

## Context files (official)
- Startup load order: `.hermes.md` -> `AGENTS.override.md` -> `AGENTS.md` -> `CLAUDE.md` -> `.cursorrules` (first match only); SOUL.md always loaded independently as identity. Source: https://hermes-agent.nousresearch.com/docs/user-guide/features/context-files
- AGENTS.md chains from git root to CWD; subdirectory AGENTS.md discovered progressively during the session.
- All context files are prompt-injection scanned; suspicious patterns block the file.

## Separation-of-concerns mapping for a specialist profile
- SOUL.md: who the agent is, tone, risk posture, approval defaults (e.g., read-only by default, evidence-first), what to refuse.
- AGENTS.md (per workspace if needed): environment paths, server versions, conventions.
- Skills: procedural workflows (tool-specific commands, verification steps).
- config.yaml: model, toolsets, terminal.cwd, approval gates — not persona text.

## Community examples (NOT authoritative — illustration only)
- magnus919/hermes-profiles (github.com/magnus919/hermes-profiles, MIT, created 2026-06): curated SOUL.md+profile.yaml specialist profiles; pattern worth noting: each profile states "first principles and output contract" in SOUL.md. Label any use: community example.
- Gist vetchj88/36912ddb9002ceef46f75066244e34c4: dynamic SOUL.md injection for subagents. Community example.

## Role-research sources verified for the Windows-sysadmin profile (Aegis)
- Microsoft enterprise access model / tiering: https://learn.microsoft.com/en-us/security/privileged-access-workstations/privileged-access-access-model
- Microsoft Security Compliance Toolkit: https://learn.microsoft.com/en-us/windows/security/operating-system-security/device-management/windows-security-configuration-framework/security-compliance-toolkit-10
- CIS Windows Server benchmarks (latest: Server 2025 v2.1.0, Server 2022 v5.1.0): https://cisecurity.org/benchmark/microsoft_windows_server
- NIST NICE SP 800-181 System Administrator work role: https://nist.gov/document/nistsp800-181pdf
- Practitioner: Sean Metcalf, ADSecurity.org (e.g., adsecurity.org/?p=1667, unconstrained delegation) — practitioner opinion, not fact.