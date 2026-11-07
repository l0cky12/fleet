# IT-Ops Orchestrator Validation Note

A verified Hermes v0.19.0 profile build used this sequence for a lean cross-domain IT-operations coordinator:

1. Create with `hermes profile create it-ops-orchestrator --no-skills --no-alias --description ...`.
2. Inspect the profile immediately; creation may omit `config.yaml`. Write a minimal profile-local config with the exact provider/model, `agent.reasoning_effort`, finite `agent.max_turns`, `approvals.mode: manual`, `security.redact_secrets: true`, and `platform_toolsets.cli: [delegation, file, skills, web]`.
3. Write a compact safety-gated `SOUL.md` and one class-level local skill under `skills/it-ops-orchestration/SKILL.md`. If the current session is under another profile, the skill write guard requires explicit user authorization before using the cross-profile write path.
4. Validate independently with `hermes -p NAME profile show`, `config check`, `tools list`, `skills list --source local --enabled-only`, and `mcp list`. Treat the effective tool table and enabled-skill table as authoritative, not only YAML or profile metadata.
5. Run a harmless smoke query with the skill preloaded: `hermes -p NAME chat -Q -s it-ops-orchestration -q '...'`. Capture the smoke exit code separately from config validation. A successful response that explicitly performs no commands, file changes, or system contact verifies provider routing and safety behavior.

Observed result: model/provider resolved as `gpt-5.6-terra (openai-codex)`, config version 33 passed, exactly four requested toolsets were effective, one local skill was enabled, MCP was empty, and the smoke exited 0. An unavailable optional `tirith` binary produced a degraded-scanner warning while the smoke still succeeded; report this separately rather than treating it as profile failure.
