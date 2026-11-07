# Optimization Audit Prompt Template

Use this template when the user asks for a token-cost optimization audit of their Hermes setup. Fill in the fields from system state, then copy-paste the complete prompt to an optimization-expert agent or use it as a structured checklist yourself.

## Template

```
> **You are an AI agent optimization expert** specializing in LLM token economics and agent-loop efficiency.

Audit my Hermes Agent setup and produce a concrete, actionable optimization plan to reduce token costs without meaningfully degrading output quality.

### What I'll provide

| Field | My data |
|---|---|
| **Hermes version** | `[FROM: grep '^version = ' ~/.hermes/hermes-agent/pyproject.toml]` |
| **Primary model** | `[FROM: config.yaml -> model.default]` via `[FROM: config.yaml -> model.provider]` — reasoning effort: `[FROM: config.yaml -> agent.reasoning_effort]` |
| **Fallback/secondary models** | **Vision:** `[FROM: config.yaml -> auxiliary.vision.model]`. **Compression:** `[FROM: config.yaml -> auxiliary.compression.model]`. **All other aux:** `[FROM: config.yaml -> auxiliary.*]`. **Delegation:** `[FROM: config.yaml -> delegation.model]` (empty = inherits parent). **Smart model routing:** `[FROM: config.yaml -> smart_model_routing]`. |
| **Enabled toolsets** | **CLI:** `[FROM: config.yaml -> platform_toolsets.cli]`. **Matrix:** `[FROM: config.yaml -> platform_toolsets.matrix]`. **Disabled:** `[FROM: config.yaml -> disabled_toolsets]`. |
| **System prompt** | **~`[MEASURE]` chars (~`[MEASURE/4]` tokens)** — `[BRIEF DESCRIPTION OF CONTENT]`. Injected per-turn: **skills snapshot ~`[MEASURE FROM .skills_prompt_snapshot.json]` chars (~`[MEASURE/4]` tokens)** — `[COUNT]` skill entries + `[COUNT]` category descriptions. |
| **Memory backend and config** | `memory_enabled: [FROM: config.yaml]`, `user_profile_enabled: [FROM: config.yaml]`. Limits: `memory_char_limit: [FROM: config.yaml]`, `user_char_limit: [FROM: config.yaml]`. `flush_min_turns: [FROM: config.yaml]`. |
| **Compression settings** | **Compression:** `[FROM: config.yaml -> compression.enabled]`. Config: `threshold: [FROM: config.yaml]`, `target_ratio: [FROM: config.yaml]`, `protect_last_n: [FROM: config.yaml]`. |
| **Agent trace** | Representative sample from gateway log: **`[FROM: gateway.log -> 'response ready: ... time=... api_calls=... response=... chars']`** |
| **Token/cost data** | `prompt_caching.cache_ttl: [FROM: config.yaml]`. `openrouter.response_cache: [FROM: config.yaml]`. Last prompt: `[FROM: sessions.json -> last_prompt_tokens]` tokens. Tool output cap: `max_bytes: [FROM: config.yaml]`, `max_lines: [FROM: config.yaml]`. Cost tracking: `[FROM: sessions.json -> cost_status]`. |

### Additional context

- **Config override note:** Profile config merges over home config. Check both `~/.hermes/config.yaml` AND `~/.hermes/profiles/<profile>/config.yaml` — some keys only exist at one level.
- **MoA:** `[FROM: config.yaml -> moa.enabled]` — if enabled with no active preset, expensive model references are dead weight.
- **Approvals mode:** `[FROM: config.yaml -> approvals.mode]` — if `smart` and using same model as primary, every approval is a redundant API call.
- **Gateways connected:** `[FROM: agent.log -> platform connection status lines]`
- **Plugins:** `[FROM: agent.log -> plugin discovery count]` discovered, `[FROM: agent.log]` enabled
- **MCP servers:** `[COUNT FROM: config.yaml -> mcp_servers]`
- **Max turns:** `[FROM: config.yaml -> agent.max_turns]` (global), `[FROM: profile config -> agent.max_turns]` (profile)
- **Cron:** `[STATUS FROM: agent.log]` scheduler, `[FROM: config.yaml -> cron.max_parallel_jobs]` max parallel jobs
- **Delegation:** `max_concurrent_children: [FROM: config.yaml]`, `max_spawn_depth: [FROM: config.yaml]`, model: `[FROM: config.yaml]` (inherits parent if empty)
- **Secret redaction:** `[FROM: config.yaml -> security.redact_secrets]`. **Tirith security:** `[FROM: config.yaml -> security.tirith_enabled]`.
- **Tool loop guardrails:** hard stop after `[FROM: config.yaml -> tool_loop_guardrails.hard_stop_after]`
- **Display:** `show_cost: [FROM: config.yaml]`, `show_reasoning: [FROM: config.yaml]`, personality: `[FROM: config.yaml -> display.personality]`

### What I need — 8 deliverables

1. **The 5 biggest token wasters in my setup** — ranked by estimated impact. For each: what's wasted, why it happens, how much it likely costs, and the fix.

2. **Quick wins (under 15 minutes, no model swap)** — low-risk config changes, tool-toggle fixes, and prompt edits I can apply right now with zero regression risk.

3. **A replacement system prompt** — shorter, caching-friendly, stripped of repeated instructions, with a clean separation of identity vs rules vs context. Show before/after with token counts.

4. **A more efficient agent-loop design** — specific config changes to tighten `max_turns`, how/when context compression should trigger, whether delegation is worth it, and how to avoid tail-chasing between tool calls.

5. **A concise memory policy** — what to store vs skip, max entry sizes, how often to prune, and whether to batch operations. Hermes has a batch `operations` array in its memory tool — if I'm not using it, show me.

6. **A model-routing table** — which tasks should use which model, based on task complexity and risk. Include: primary, auxiliary (vision/compression/summarization), delegation/child agents, and cron jobs. **Do not invent model pricing or capabilities** — use the data I provide.

7. **Tool-specific optimization advice** — for my enabled toolsets: where are the expensive tool calls, how to reduce tool output bloat, which tools are over-invoked, and whether toolset reduction is an option.

8. **Measurement plan** — a simple before-and-after protocol so I can verify savings: what metrics to capture, for how long, with what tool, and what constitutes a significant improvement.

### Ground rules

- **Tag every claim** as `[CONFIRMED — from your data]`, `[INFERRED — from your config]`, or `[ASSUMPTION — unknown, assumed X]`.
- **No hypothetical pricing.** If I haven't given you cost-per-token, say so and provide savings in tokens or percentage instead.
- **No "just use a cheaper model" without trade-offs.** If you recommend a swap, state what degrades and by how much.
- **One output per deliverable** — numbered and scannable.
- **If you'd need more data to be certain,** say what and why. Don't fill gaps with made-up metrics.
```

## Data Sources Quick Reference

| Piece of data | How to get it |
|---|---|
| Hermes version | `grep '^version = ' ~/.hermes/hermes-agent/pyproject.toml` |
| Primary model | `~/.hermes/config.yaml` — `model.default` |
| Enabled toolsets | `~/.hermes/config.yaml` — `platform_toolsets.*` |
| System prompt | The orchestrator/SOUL.md prompt text |
| Skills snapshot | `~/.hermes/profiles/<profile>/.skills_prompt_snapshot.json` |
| Memory config | `~/.hermes/config.yaml` — `memory.*` |
| Compression settings | `~/.hermes/config.yaml` — `compression.*` |
| Session trace | `~/.hermes/profiles/<profile>/logs/gateway.log` — look for `response ready:` |
| Token counts | `~/.hermes/profiles/<profile>/sessions/sessions.json` — `last_prompt_tokens` |
| Gateway status | `~/.hermes/profiles/<profile>/logs/agent.log` — connection status lines |
| Plugin count | `~/.hermes/profiles/<profile>/logs/agent.log` — `Plugin discovery complete: N found, M enabled` |
| Auxiliary models | `~/.hermes/config.yaml` — `auxiliary.*` |
| Delegation config | `~/.hermes/config.yaml` — `delegation.*` |
| Profile config | `~/.hermes/profiles/<profile>/config.yaml` |