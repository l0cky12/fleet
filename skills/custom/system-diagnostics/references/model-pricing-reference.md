# Model Pricing Reference (Mid-2026)

Current pricing for models commonly used in Hermes profiles. Prices are from OpenRouter and OpenAI Codex as of July 2026. Always verify against live provider catalogs before making cost-critical decisions.

## OpenRouter Models

| Model | Input $/1M | Output $/1M | Cache Read $/1M | Notes |
|-------|-----------|------------|----------------|-------|
| deepseek/deepseek-v4-flash | ~$0.09 | ~$0.18 | ~$0.028 | 284B MoE, 13B activated, 1M context. Fast inference. Both thinking and non-thinking modes. |
| deepseek/deepseek-v4-pro | ~$0.44 | ~$0.87 | ~$0.0036 | 1.6T MoE, 49B activated, 1M context. Advanced reasoning. Both thinking and non-thinking modes. |
| anthropic/claude-sonnet-4 | ~$3.00 | ~$15.00 | ~$0.30 | Via Vertex/Bedrock. Strong tool-use reliability. No separate reasoning-effort control. |
| google/gemini-3.5-flash | ~$0.15 | ~$0.60 | varies | Common fallback model. Fast, cheap, good for simple tasks. |

## OpenAI Codex

| Model | Pricing | Notes |
|-------|---------|-------|
| gpt-5.6-terra | OAuth/Codex subscription | Pricing not publicly available. Use relative comparisons vs OpenRouter models. |

## Cache Hit Rate Patterns

- **DeepSeek direct** — ~90% cache hit rate on input tokens. Effective input cost is ~$0.04-0.05/M for V4 Pro, ~$0.03/M for V4 Flash.
- **OpenRouter routed** — cache hit rates vary by provider. DeepSeek via OpenRouter routes to DeepSeek direct ~50% of the time.
- **Claude Sonnet 4** — 50-85% cache hit rate depending on provider (Vertex usually higher than Bedrock).

## Effective Cost Comparison

For a typical task with 10K input tokens + 2K output tokens:

| Model | Input Cost | Output Cost | Estimated Total (no cache) | Estimated Total (with cache) |
|-------|-----------|------------|--------------------------|-----------------------------|
| V4 Flash | $0.0009 | $0.00036 | ~$0.0013 | ~$0.0006 |
| V4 Pro | $0.0044 | $0.00174 | ~$0.0061 | ~$0.0022 |
| Claude Sonnet 4 | $0.03 | $0.03 | ~$0.06 | ~$0.03 |
| GPT-5.6 Terra (Codex) | N/A | N/A | Unknown | Unknown |

## Reasoning Token Overhead

When `reasoning_effort` is set to `high` or `maximum`, the model generates hidden reasoning/buffer tokens that are not counted in the visible output token count:

- **V4 Flash thinking mode**: ~1.5-2x hidden tokens vs visible output
- **V4 Pro thinking mode**: ~2-3x hidden tokens vs visible output
- **Claude Sonnet 4 extended thinking**: ~3-5x hidden tokens (primarily via cache write)

Factor these multipliers into cost estimates when comparing reasoning levels.

## Cost Ratio Summary

| Ratio | Value |
|-------|-------|
| V4 Flash : V4 Pro | ~1:5 input, ~1:5 output |
| V4 Flash : Sonnet 4 | ~1:33 input, ~1:83 output |
| V4 Pro : Sonnet 4 | ~1:7 input, ~1:17 output |
| High vs Medium reasoning (V4 Pro) | ~1.3-1.5x total cost (hidden thinking tokens) |
| High vs Medium reasoning (Sonnet 4) | ~1.5-2x total cost (extended thinking overhead) |

## Verification

Always verify pricing against the live provider catalog before hard cost decisions:

- OpenRouter: `https://openrouter.ai/api/v1/models` (returns model list with pricing)
- Individual model: `https://openrouter.ai/<provider>/<model-slug>` (pricing page)

Last updated: 2026-07-22