# Auxiliary Model Optimization

Methodology for selecting cost-effective auxiliary models per profile task.

## The Query

OpenRouter pricing data changes. Always query live:

```bash
curl -s https://openrouter.ai/api/v1/models | python3 -c "
import json,sys
data = json.load(sys.stdin)
for m in data.get('data', data):
    n = m.get('id','')
    p = m.get('pricing',{})
    prompt = float(p.get('prompt',0))
    completion = float(p.get('completion',0))
    sp = m.get('supported_parameters',[])
    ctx = m.get('context_length','?')
    if prompt > 0:
        print(f'{n:55s}  ctx={str(ctx):>6s}  \${prompt*1e6:.2f}/\${completion*1e6:.2f}  total=\${(prompt+completion)*1e6:.2f}')
"
```

## Filtering

Apply these filters in order:

1. **Context length ≥ 8K** for compression tasks, ≥ 128K for chat-heavy profiles
2. **Total cost ≤ 60% of model.default** — otherwise just share the main model
3. **Structured outputs** in `supported_parameters` for approval.json_mode
4. **Active on OpenRouter** — skip models with no recent inference time

## Task-to-Model Matching Rubric

| Task | Complexity | Key requirement | Sweet spot |
|---|---|---|---|
| **compression** | Medium | Concise summarization, 32K+ context | 8B-24B instruct, $0.10-$0.15/M |
| **approval** | Low | Binary classification, structured_outputs | 8B instruct, $0.10-$0.15/M |
| **title_generation** | Low | One-line extraction from first messages | 8B instruct, $0.10-$0.15/M |
| **curator** | Medium | Skill evaluation, reasoning about freshness | 8B-24B instruct, $0.10-$0.15/M |

## Worked Example: office-productivity profile build

**Main model:** `deepseek/deepseek-v4-flash` at $0.28/M total.

### Step 1: Query cheap models

Models at $0.05-$0.15/M total with 8B+ parameters and 32K+ context:

| Model | Cost/M | Context | Params | structured_outputs |
|---|---|---|---|---|
| `mistralai/mistral-small-24b-instruct-2501` | $0.13 | 32K | 24B | yes |
| `meta-llama/llama-3.1-8b-instruct` | $0.13 | 131K | 8B | yes |
| `qwen/qwen-2.5-7b-instruct` | $0.14 | 32K | 7B | yes |
| `ibm-granite/granite-4.1-8b` | $0.15 | 131K | 8B | yes |
| `google/gemma-3-4b-it` | $0.15 | 131K | 4B | yes |
| `microsoft/phi-4` | $0.21 | 16K | 14B | yes |

### Step 2: Match per task

| Task | Selected model | Cost/M | Rationale |
|---|---|---|---|
| **compression** | `mistralai/mistral-small-24b-instruct-2501` | $0.13 | 24B handles summarization well; 32K context is enough for a session |
| **approval** | `meta-llama/llama-3.1-8b-instruct` | $0.13 | 8B more than enough for binary classification; 131K context is future-proof |
| **title_generation** | `meta-llama/llama-3.1-8b-instruct` (reuse) | $0.13 | Same model as approval — keeps provider entries minimal |
| **curator** | `mistralai/mistral-small-24b-instruct-2501` | $0.13 | 24B handles skill-judgment calls better than 8B |

### Step 3: Cost savings

- **Before:** All 4 aux tasks at $0.28/M (matching main model) = $1.12/M for 4M tokens
- **After:** $0.13/M avg across 4 tasks = $0.52/M for 4M tokens
- **Savings:** ~54% on auxiliary tokens

### Step 4: Written config block

```yaml
auxiliary:
  compression:
    provider: openrouter
    model: mistralai/mistral-small-24b-instruct-2501
    timeout: 120
  approval:
    provider: openrouter
    model: meta-llama/llama-3.1-8b-instruct
  title_generation:
    provider: openrouter
    model: meta-llama/llama-3.1-8b-instruct
  curator:
    provider: openrouter
    model: mistralai/mistral-small-24b-instruct-2501
```

## Pitfalls

- **Don't assume today's prices hold.** Always query OpenRouter's `/api/v1/models` at build time, not from this reference.
- **Don't mix providers for auxiliaries unless needed.** Sticking to openrouter for all aux entries avoids provider-routing edge cases.
- **Don't set `reasoning_effort` on auxiliary models** — none of these tasks need reasoning, and smaller models may not support it.
- **Don't over-optimize.** If the main model costs $0.07/M total, there's nothing meaningful to save — share the main model for all auxiliaries.
- **Check each candidate against the profile's `_context_version`.** Very old config formats may not have `auxiliary.*` structure at all — migrate first.
