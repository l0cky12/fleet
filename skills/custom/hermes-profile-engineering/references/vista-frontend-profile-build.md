# Vista frontend profile build — session evidence

Worked example of orchestrating a create-only builder (`hephaestus`) to produce a
lean senior frontend/UI-engineer developer profile named `vista`.

## Dispatch mechanism (orchestrator → hephaestus)

The orchestrator does NOT build the profile itself. It writes a self-contained
delegation contract to a task file, then invokes:

```bash
export PATH="/home/liam/.hermes/profiles/orchestrator/home/.local/bin:$PATH"
cd /home/liam/Projects
hermes --profile hephaestus chat -q "Read /home/liam/Projects/vista-build-task.md completely, then execute the complete Vista profile build and validation described there. ..."
```

- The wrapper at `<active-profile>/home/.local/bin/hermes` execs the venv binary;
  `command -v hermes` misses it unless that dir is on PATH.
- The CLI pre-parses `--profile NAME` and sets `HERMES_HOME` to
  `/home/liam/.hermes/profiles/NAME/` before imports.
- Run long (10–30 min) as `terminal(background=true, notify_on_complete=true)`.
- Independently re-verify the builder's claims afterwards: re-read the created
  files and rerun `config check`, `doctor`, a smoke `chat -q`, `profile list`
  yourself. A builder may hit its turn budget and return a truncated self-report.

## Delegation contract shape (what the builder must be told)

Because the builder knows nothing of the orchestrator conversation, the task file
is fully self-contained and includes: objective; exact profile path; the file
tree to produce; SOUL.md structure; model chain; toolset allowlist; MCP set; the
`.env` credential rule; the exact skills to create (names + scope); external CLI
verification; model-slug verification; a validation checklist (config check,
doctor, real smoke test, profile list); and the report contract (paths, model IDs,
MCP servers, real command output, never print secrets).

## Model chain (resolved against live OpenRouter catalog Aug 2026)

- Primary: `anthropic/claude-sonnet-5` (strongest current Sonnet-class code model).
- Fallback (coding specialist): `openai/gpt-5.6-terra` at `agent.reasoning_effort: medium`.
  Interpretation of user shorthand "openai/codex terra medium" → OpenRouter
  Codex-class Terra model, medium reasoning. Keep `medium`; do not use an
  expensive max-reasoning profile for routine UI edits.
- Optional deep/review: `anthropic/claude-opus-5` — not hard-coded into config,
  surfaced only for unusually complex work.
- Verify slugs against `/home/liam/.hermes/profiles/oracle/cache/openrouter_model_metadata.json`
  or the live `/api/v1/models` before writing. Codex-class ids present: `openai/gpt-5.6-terra`
  (1.05M ctx), `openai/gpt-5.3-codex`, `openai/gpt-5.2-codex`; Sonnet: `anthropic/claude-sonnet-5`.

## Toolset + MCP (minimal set — user decision)

- Built-in toolsets: `file`, `terminal`, `browser`, `vision`, `skills`, `memory`,
  `code_execution`, `todo`, `clarify`. No backend/devops/db/infra toolsets.
- MCP: only **GitHub** (`npx -y @modelcontextprotocol/server-github`) + **one**
  docs/framework-lookup server. Deliberately NO filesystem MCP (built-in `file`
  duplicates it) and NO browser MCP (built-in `browser` covers it). Rationale:
  avoids multiple servers doing the same job.

## `.env` credential quirk (must-do)

- The global `~/.hermes/.env` OpenRouter key returns 401 (dead). The working key
  lives in the **orchestrator** profile's `.env`. New profiles must copy it:
  `grep OPENROUTER_API_KEY /home/liam/.hermes/profiles/orchestrator/.env >> <new>/.env`,
  plus `GITHUB_TOKEN` from a working profile (e.g. oracle). Otherwise the new
  profile shows "logged out" on OpenRouter.
- Never echo/print the values; set `.env` perms 600.
- A spawned profile process can exit doing nothing when its own `.env` holds an
  absent/rejected key — the reliable dispatch route is the orchestrator's own
  validated credentials.

## External coding CLIs (npx-resolved)

- `npx @openai/codex` → Codex CLI (resolves to codex-cli 0.146.0 in this env).
- `npx @anthropic-ai/claude-code` → Claude Code (2.1.197; npx installs on demand).
- `command -v` / `type -a` return nothing even though they work — they live under
  the active profile's home, not the default PATH. Verify with npx.
- The profile's SOUL Tool Strategy must carry the exact npx invocation so the
  agent shells out correctly; these CLIs never replace the agent's own reasoning.

## Four skills (no more, no less)

`frontend-implementation`, `ui-debugging`, `frontend-testing`, `ui-review` — one
per class of frontend work, non-overlapping.

## Guardrails baked into SOUL Working Rules

Inspect the repo before editing; match existing patterns; simple reusable
components over premature abstraction; local-state-first; Server Components when
possible; handle loading/error/empty/success; typed TS, no needless `any`;
mobile-first responsive; keyboard a11y + semantic HTML default; respect
`prefers-reduced-motion`; minimal deps; run lint/type-check/build before done;
NEVER auto-introduce shadcn/Radix/MUI/Chakra unless the repo already uses one
(ask first when it materially affects implementation); intentional visual
decisions, not template UI.
