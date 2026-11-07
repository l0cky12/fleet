# gstack Ecosystem Evaluation — Worked Example

Evaluated: 2026-07-24
Source: https://github.com/garrytan/gstack (124K stars)

## What It Is

gstack is Garry Tan's (YC CEO) Claude Code personal software factory — ~30 opinionated slash commands that turn Claude Code into a virtual engineering team: CEO, designer, eng manager, QA lead, security officer, release engineer, and more.

## Model Lock-In

**Hard blocker unless user adopts Anthropic separately.**

- gstack is a `.claude/skills/` directory of Claude Code slash commands
- Requires Claude Code CLI (`npm install -g @anthropic-ai/claude-code`)
- Requires Anthropic API key or Claude Pro/Max subscription
- User's primary model: DeepSeek via OpenRouter — no compatibility

## Billing Split

Adopting gstack = adding a second AI billing pipeline (Anthropic) on top of existing OpenRouter spend. No shared billing possible.

## Architecture Role

gstack runs as a first-class citizen inside Claude Code. For Hermes users, it would be a second-class citizen:
- Spawned via `claude -p` (print mode) or tmux+`claude` (interactive)
- Context loss between Hermes session and Claude Code session
- No Hermes skill/tool integration — gstack commands only work inside Claude Code

## Feature Overlap Map

| gstack feature | Hermes equivalent | Coverage |
|---|---|---|
| `/cso` (security audit) | `security-engineer` profile + 817 cybersecurity skills | ✅ Overlaps fully |
| `/review` (code review) | `code-reviewer` profile + `github-code-review` skill | ✅ Overlaps |
| `/qa` (browser QA) | Hermes browser-use plugin (installed, not enabled) | ⚠️ Gap — gstack has real browser QA |
| `/autoplan` (review pipeline) | `orchestrator` profile + `delegate_task` | ✅ Similar pattern |
| `/ship` (release pipeline) | No direct equivalent | ⚠️ Partial gap |
| `/design-shotgun` / `/design-html` | Not applicable to K-12 IT work | ❌ Not relevant |
| `/office-hours` (CEO thinking) | Not applicable to K-12 IT work | ❌ Not relevant |
| `/document-release` | `wiki-researcher` profile | ✅ Overlaps |
| `/learn` (cross-session memory) | Hermes `memory` + `session_search` + skills | ✅ Overlaps |
| `/careful`/`/freeze`/`/guard` | Tool-level guardrails | ✅ Similar concept |
| 23 slash commands total | 817 cybersecurity skills + specialist profiles | ✅ User's coverage is broader |

## Real Gaps

The **one** genuine gap is browser QA — a real Chromium browser that clicks through an app, takes screenshots, and reports bugs. Everything else either overlaps or isn't relevant to the user's workflow.

## Relevance to User's Work

User is a K-12 IT admin (PaperCut, Zabbix, AD, Hyper-V, Intune, Dell 1:1). gstack's strengths are product-building workflows:
- CEO strategy → not applicable
- Design mockups → not applicable
- Sprint management → not applicable  
- Release pipeline → partial (user pushes git manually)
- Browser QA → potentially useful for web app testing

## Overhead Assessment

| Cost | Detail |
|-----|--------|
| CLI install | `npm install -g @anthropic-ai/claude-code` |
| Auth setup | Claude Pro/Max subscription or API key |
| Billing management | Second provider to track |
| Maintenance | Claude Code auto-updates, gstack `/gstack-upgrade` |
| Context friction | Spawning Claude Code from Hermes = lost session context |
| Feature duplication | 23 commands, most already covered by existing Hermes setup |

## Verdict

**Not worth adopting.** Three reasons:

1. **Model mismatch** — gstack is Claude Code / Anthropic-only. User is on DeepSeek via OpenRouter.
2. **Low overlap value** — gstack's strengths are product-building workflows. User is a K-12 IT admin.
3. **Architecture friction** — running gstack as a second-class citizen inside Hermes-spawned Claude sessions adds complexity, fragility, and cost.

**Alternative**: If the user wants browser QA, enable the Hermes `browser-browser-use` plugin instead — no separate billing, no ecosystem lock-in, no context loss.