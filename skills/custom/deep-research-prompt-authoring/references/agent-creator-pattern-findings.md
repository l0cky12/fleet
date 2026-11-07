# Agent-creator / profile-builder pattern: research findings (2026-08-30)

Condensed knowledge bank from a validated Oracle deep-research run (38 tool calls, real GitHub/doc fetches; full report delivered to Liam in chat). Reuse when authoring or discussing profile-builder/agent-creator prompts, or when designing a Hephaestus-style builder.

## The pattern
A meta-agent whose identity file is about making other identity files. Recurring design elements: create-only boundary, interview-first elicitation, evidence-gated validation, least privilege, persona(SOUL.md)/procedure(skill) separation.

## Examples and author motivations
- **Anthropic agent-creator** (anthropics/claude-code, plugins/plugin-dev/agents/agent-creator.md): official reference; tools locked to [Write, Read]; 4-step process; motivation: automate agent creation "using proven patterns from Claude Code's internal implementation". The pattern every community implementation derives from.
- **Jamie-BitFlight/claude_skills plugin-creator**: 30-plugin/78-agent/238-skill toolkit + skilllint validation; motivation: stop recurring hand-rolled failures (frontmatter YAML silently failing, oversized skills truncated, weak trigger descriptions causing misrouting).
- **keysersoose/claude-agent-builder**: interview -> propose -> approve -> build -> verify; motivation: "juggling 7 different primitives, scattered docs, starting from blank Markdown every time". Introduced context-scan-first elicitation: scan the environment, only ask what cannot be inferred.
- **codegraphtheory/hermes-profile-template**: closest Hermes analog ("Hermes Profile Architect" SOUL.md producing an installable profile repo); motivation: literal repo generation validated by `hermes profile install`.
- **NeoSkillFactory/soul-creator**: no-LLM CLI template generator; motivation: "eliminate 30-60 minutes of manual setup".
- **Hermes dashboard profile builder** (NousResearch/hermes-agent PR, commit d986bb0c): 5-step wizard, "nothing writes to disk until Review" - strongest pre-commit gate found.
- **clawsouls/soulspec**: SOUL.md open standard + SoulScan (53 automated checks: identity contradictions, boundary gaps, persona hijacking); motivation: "every AI agent forgets who it is".
- Adjacent: VoltAgent/awesome-claude-code-subagents (per-role tool whitelists), ddawnlll/hephaestus (hypothesis-driven SOUL variants: challenger/arbiter/reflector), OpenClaw `agents add` (creation as framework CLI).

## Boundary-enforcement model (5 boundaries)
1. SCOPE (create-only vs read-only) - SOUL rule, tool restriction, framework isolation
2. ELICITATION (interview gate, context-first) - SOUL procedure rule
3. APPROVAL (pre-write design gate) - proposal phase, manual approval mode
4. VALIDATION (real CLI output, linter, security scan, smoke test) - validation script, CI
5. LEAN-PRIVILEGE (model tier, minimal tools, no speculative MCP) - config/frontmatter

## Upgrades for a Hephaestus-style builder (analysis, not applied)
1. Context-scan phase before the first interview question.
2. Schema/frontmatter validation of generated SOUL.md beyond smoke chat.
3. Security scan of generated profiles (SoulScan-style contradiction/injection checks).
4. Explicit commented tool whitelist in each generated config.
5. Explicit design-review gate between interview and build ("here is the persona, approve?").
6. Avoid becoming a subroutine of a larger workflow - that erodes the create-only boundary.

## Known gaps in the evidence
Several motivation quotes are single-source (hermes-profile-template, ddawnlll) without commit permalinks; no dedicated Gemini CLI agent-creator found as of Aug 2026; "lean" means enforced-by-tooling (Anthropic) vs delegated-to-user (Hermes dashboard).
