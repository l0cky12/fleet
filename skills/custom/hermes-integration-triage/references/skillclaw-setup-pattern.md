# SkillClaw Setup on Hermes (Orchestrator Profile)

SkillClaw is an autonomous skill evolution system — runs a local API proxy, intercepts LLM calls, records session data, and auto-creates/improves/deduplicates skills from real interactions.

## Architecture

- **Client proxy** — local FastAPI daemon that intercepts `/v1/chat/completions` calls
- **Hermes integration** — rewrites the orchestrator's `config.yaml` to point `model.default` → `skillclaw-model` and `model.base_url` → `http://127.0.0.1:30000/v1`
- **Evolve server** (optional) — background service that reads sessions from shared storage and evolves/creates skills

## Installation

```bash
git clone https://github.com/AMAP-ML/SkillClaw.git /tmp/SkillClaw
cd /tmp/SkillClaw
bash scripts/install_skillclaw.sh
source .venv/bin/activate
```

## Configuration

Run `skillclaw setup` interactively, or set config keys directly:

```bash
# Must match the Hermes provider
skillclaw config claw_type hermes
skillclaw config llm.provider openrouter
skillclaw config llm.model_id deepseek/deepseek-v4-flash
skillclaw config llm.api_mode chat

# Point at the profile's skills directory
skillclaw config skills.dir /home/liam/.hermes/profiles/orchestrator/skills/
skillclaw config skills.enabled true

# API key is required — SkillClaw forwards to the real provider
skillclaw config llm.api_key sk-or-...

# Disable PRM for simplicity
skillclaw config prm.enabled false

# Proxy settings
skillclaw config proxy.served_model_name skillclaw-model
skillclaw config proxy.port 30000
```

## Start

```bash
skillclaw start --daemon
skillclaw status
curl http://127.0.0.1:30000/healthz
# Expected: {"ok":true}
```

## Hermes integration

On startup, SkillClaw rewrites the orchestrator's `config.yaml`:
- `model.default: skillclaw-model`
- `model.provider: custom`
- `model.base_url: http://127.0.0.1:30000/v1`

Verify with:
```bash
skillclaw doctor hermes
```

## Undo

```bash
skillclaw restore hermes
```

## Pitfalls

- **API key is required.** SkillClaw is a proxy — it needs the upstream provider's API key to forward requests. The user must provide this explicitly during setup.
- **Config rewrite is session-scoped.** The Hermes config is rewritten at the profile level. Only the profile that ran `skillclaw start` is affected.
- **Daemon persistence.** The proxy runs as a background process. If the server restarts, `skillclaw start --daemon` must be re-run. Consider a systemd user service for persistence.
- **No other profiles are automatically covered.** Each Hermes profile has its own `config.yaml`. To route another profile through SkillClaw, that profile's config must also be pointed at the proxy.
- **Skill evolution is not immediate.** The proxy records sessions. The evolve server (a separate `skillclaw-evolve-server` process) reads sessions and produces new/improved skills. Without the evolve server, SkillClaw only captures sessions — it does not evolve.