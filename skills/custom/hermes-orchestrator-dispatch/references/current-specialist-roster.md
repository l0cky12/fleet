# Installed specialist roster (as-of 2026-08, `hermes profile list`)

Always re-verify with `hermes profile list` — this is a snapshot, not authoritative.
The orchestrator system-prompt registry lists many profiles (backend-developer,
devops-engineer, ios-developer, code-reviewer, debugger, etc.) that are NOT installed
here. Roles below come from each profile's SOUL.md `## Role` block.

| Profile | Domain (from SOUL.md) |
|---------|-----------------------|
| forge | Backend Developer / API Engineer: APIs, DB/schema, auth, background jobs, testing |
| vista | Frontend Developer / UI Engineer: React/Next/Tailwind |
| anvil | DevOps / Platform Engineer: Docker, CI/CD, IaC, deployment, validation, rollback |
| argus | Code Reviewer: read-only; correctness/logic/style/tests inspection; security defects → cerberus; never implements |
| cerberus | Security Auditor: advisory read-only security-only code/diff review, local scanners, CWE-first findings; never edits/gates/posts; pipeline forge/vista → cerberus → argus |
| scribe | Documentation Agent: runbooks, guides, API docs, examples |
| oracle | Research Analyst: deep research |
| hephaestus | Agent architect: forges NEW profiles (never modifies/deletes existing) |
| wiki-researcher | KB specialist: `~/Resource/AI-Wiki/` only; read-only unless directed |
| work-email-manager | draft-only Gmail triage for ldecareaux@nomma.net |
| daedalus | Hermes setup administrator: audits/diagnoses/safely changes Hermes config, profiles, SOUL.md, model/provider settings, tools, MCP, env vars; verifies against official docs, preserves rollback. Route Hermes install/config/profile/model questions here; NOT app code, research, or content |

Typical finance-app pipeline that maps onto this roster:
forge (implement backend+templates+static) → anvil (Dockerfile/compose/env, build+run+verify)
→ argus (read-only review) → scribe (README). Route sequentially, one owner per stage.

## Model-routing architecture (as-of 2026-09-24, user's standing design)

Pattern: profiles carry a **cheap default model** for reading/planning/coordination
(config.yaml `model.default` + provider + `agent.reasoning_effort`, NOT SOUL.md —
model config lives in config.yaml; SOUL.md only instructs the routing), while
SOUL.md routes substantive production work through a **strong CLI**:

| Profile | Default (config.yaml) | Real work via |
|---------|----------------------|---------------|
| forge | deepseek-v4-pro, reasoning high | claude-code-cli → claude-opus-5.5 high |
| vista | deepseek-v4-pro, reasoning high | claude-code-cli → claude-opus-5.5 high |
| anvil | deepseek-v4-pro, reasoning high | claude-code-cli → claude-opus-5.5 high |
| talos | deepseek-v4-pro, reasoning high | claude-code-cli → claude-opus-5.5 high |
| argus | deepseek-v4-flash (retained) | codex bin → gpt-6-sol high (`codex exec -c model=gpt-6-sol -c model_reasoning_effort=high` or `codex review`) |

Rules: reviewer runs a DIFFERENT model family than the coder (argus stays off Opus);
codex work uses the `codex` binary only, never `claude`; model slugs are kept
verbatim as the user names them (`gpt-6-sol` unverified until a live run proves it).
Tool-must-be-declared-and-authed caveat applies: claude-code-cli was already in
anvil's tools list; forge/vista/talos required adding it (daedalus reports gaps).
