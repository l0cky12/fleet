# Hindsight Memory Backend — Research & Token Math

Evaluated: 2026-07-23
Source: https://hindsight.vectorize.io/

## What It Is

Hindsight is a memory server for AI agents by Vectorize. State-of-the-art on memory benchmarks (arxiv:2512.12818). Provides:
- **Retain** — store information with multi-dimensional facts
- **Recall** — TEMPR multi-strategy search (semantic, keyword/BM25, graph, temporal parallel)
- **Reflect** — LLM-synthesized answer from stored memories, shaped by mission/directives/disposition

## Hermes Integration

Two integration pages:
- **Hermes Agent** (community) — https://hindsight.vectorize.io/sdks/integrations/hermes
- **Hermes Desktop** (community) — GUI-based config, no terminal needed

### Plugin Architecture

The plugin registers via Hermes's `hermes_agent.plugins` entry point system:

| Component | Purpose |
|-----------|---------|
| pre_llm_call hook | Auto-recall — query memories, inject as ephemeral system prompt context |
| post_llm_call hook | Auto-retain — store user/assistant exchange to Hindsight |
| hindsight_retain tool | Explicit memory storage (model-initiated) |
| hindsight_recall tool | Explicit memory search (model-initiated) |
| hindsight_reflect tool | LLM-synthesized answer from stored memories |

### Connection Modes

**Cloud** (recommended for production):
- API URL: https://api.hindsight.vectorize.io
- API key: ui.hindsight.vectorize.io/connect

**Local** (embedded):
- Runs embedded Hindsight with built-in PostgreSQL
- Requires LLM API key for memory extraction/synthesis
- Daemon starts automatically on first use (first start: ~1min for PostgreSQL init)
- Logs: ~/.hermes/logs/hindsight-embed.log, ~/.hindsight/profiles/<profile>.log

## Token Cost Analysis

### Per-turn overhead (EVERY turn, even simple ones):

1. **Tool schemas**: ~200-400 tokens for hindsight_retain/recall/reflect tool definitions
2. **Auto-recall injection**: up to 4096 tokens (recallMaxTokens default) every turn
3. **Auto-retain API call**: outbound API call after every response (not LLM tokens, but API cost)

### Total: ~500-4500+ additional tokens per turn, every turn

### Impact on user's setup (88 sessions, 6110 messages):

- If average session is ~70 messages, that's 70 * 500-4500 = 35K-315K tokens per session in overhead
- Versus built-in memory: ~800 tokens/turn, no API calls, no latency

## Comparison Against User's Existing Setup

The user has:
- **Built-in memory**: ~800 tokens/turn, always active, zero config
- **Wiki** (AI-Wiki): Zero ongoing token cost, on-demand retrieval, manually curated
- **Hindsight plugin**: Installed but not configured
- **Usage**: 88 sessions, 6110 messages, ~105MB DB

### Decision Framework

| Factor | Hindsight | Wiki + Built-in |
|--------|-----------|-----------------|
| Token cost per turn | 500-4500+ | ~800 |
| Setup required | Yes (API key + config) | None |
| Recollection precision | Fuzzy/temporal | Exact (wiki) |
| Auto-recall | Yes | No (session_search on demand) |
| Auto-retain | Yes | No |
| Latency | Pre/post every turn | None |
| Ongoing cost | Yes (cloud or LLM API) | $0 |

### Recommendation for this user

For K-12 IT admin work (procedures, configs, scripts, structured tasks):
- Wiki + built-in memory is more efficient
- Precision matters more than conversational recall
- Token overhead isn't justified for structured workflow
- Re-evaluate if user starts doing long-form research/planning across many sessions