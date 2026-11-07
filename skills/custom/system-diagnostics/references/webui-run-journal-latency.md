# WebUI Run Journal Latency Diagnostics

## When to use

When a user's WebUI chat responses take minutes per message and you need to identify where the time goes — TTFT, prompt size, turn count, clarify gates, or provider slowness.

## Source files

Run journals live at:
```
~/.hermes/webui/sessions/_run_journal/<session_id>/<run_id>.jsonl
```

Each JSONL file is one agent run (one user message through to completion). Events have:
- `created_at` — unix timestamp (float seconds)
- `event` — type: `run_start`, `reasoning` (per-turn reasoning spans), `tool`/`tool_complete` (tool invocations), `token` (streamed tokens), `interim_assistant`, `clarify`+`tool_complete` for gate wait, `done`, `stream_end`
- `payload.usage` — only at `done`/`stream_end`: `ttft_ms`, `duration_seconds`, `input_tokens`, `output_tokens`, `cache_read_tokens`, `cache_write_tokens`, `cache_hit_percent`, `last_prompt_tokens`
- `payload.usage.used_model` — the model slug for this run

Session creation logs are in the Docker container logs:
```
docker logs hermes-webui 2>&1 | grep -iE 'session/new|models|provider.catalog|fallback'
```

## Measurement procedure

### 1. Wall time per run
```
first event's created_at to done/stream_end's created_at.
Convert to minutes (divide by 60).
```

### 2. Time-to-first-token (TTFT)
```
From usage.ttft_ms at the done event.
This is how long the LLM provider took to return the first token for the
initial prompt — includes prompt prefill and provider-side queueing.
```

### 3. Prompt token size
```
From usage.last_prompt_tokens at the done event.
120k-170k with ~46% cache hit = ~60-90k new tokens pre-filled per turn.
Huge values mean a heavy profile (orchestrator with full SOUL + skills index).
```

### 4. Cache hit rate
```
From usage.cache_hit_percent.
Values below 60% indicate poor prompt caching — the prompt content or
ordering changes enough between turns that the provider cannot reuse
prefill. Values vary widely between runs; low cache hit means every turn
prefills from scratch.
```

### 5. Turn count (approximation)
```
Count the 'reasoning' events or 'tool' events.
Each reasoning burst + optional tool call is roughly one agent turn.
A run with 50 reasoning events and 12 tool calls means ~12-50 turns.
```

### 6. Clarify/approval gate waits
```
Gaps between a 'tool' event with the name 'clarify' and its subsequent
'tool_complete' event. Gaps >30s = user thinking time or the 3600s
default timeout. A single clarify can park a run for an hour.
```

### 7. Provider-catalog slowness (session creation, not per-message)
```
Check container logs for 'live provider-catalog rebuild exceeded Xs budget'.
The 'session/new' API endpoint rebuilds the provider model catalog on every
session start, which requires a live OpenRouter/API call. Takes 4-64s when
container network is slow.
```

### 8. Config settings that drive latency

Cross-reference what was running:
- `agent.max_turns` — default 60. Direct multiplier on per-message time.
- `agent.reasoning_effort` — high adds hidden reasoning token cost per turn.
- `model.default` / `model.provider` — which model and route; some providers queue deepseek-v4-flash for 26-200s TTFT.
- Skills snapshot size (`~/.hermes/profiles/<profile>/.skills_prompt_snapshot.json`) — largest prompt overhead source.
- `toolsets` and `disabled_toolsets` — every tool schema added to the prompt.

## Bottleneck classification

| Symptom | Likely cause | Fix direction |
|---------|-------------|---------------|
| High TTFT (10-200s) | Slow provider prefill on large prompt; provider-side queueing | Reduce prompt size; switch to a model/provider with faster prefill and better prompt caching |
| High last_prompt_tokens (120-170k) | Heavy SOUL.md + many skills injected into every turn | Use a lean chat profile (not the orchestrator) for WebUI; trim skills list; compress SOUL.md |
| Many reasoning+broad tool events (30-60 reasoning bursts, 10+ tools) | High max_turns + reasoning_effort: high | Lower max_turns (~20); set reasoning_effort: medium or minimal |
| Large gaps between clarify tool and tool_complete (60-3600s) | Clarify/approval gate waiting for user response | Lower clarify timeout; reduce clarify trigger frequency in profile config |
| 4-64s session/new + 'provider catalog rebuild exceeded budget' in logs | Live provider catalog rebuild over slow container network | Prefetch catalog out-of-band; check container DNS/outbound latency |
| Low cache_hit_percent (<50%) | Prompt structure changes between turns; provider caching disabled | Stabilize system prompt prefix across turns; enable provider-side prompt caching |
| Single 3600s gap between events with no clarify marker | A tool call (delegate_task, web_extract, etc.) hung for the full timeout | Check the tool that was running; reduce its timeout; check network to the tool target |

## Python analysis script template

```python
import json, glob, os

for f in sorted(glob.glob('/home/liam/.hermes/webui/sessions/_run_journal/*/*.jsonl'),
                key=os.path.getmtime, reverse=True)[:10]:
    start = end = None
    ttfts, prompts = [], []
    for line in open(f):
        try: e = json.loads(line)
        except: continue
        ev = e.get('event')
        ts = e.get('created_at')
        if start is None: start = ts
        if ev in ('done', 'stream_end'): end = ts
        u = (e.get('payload') or {}).get('usage') or {}
        if u.get('ttft_ms'):
            ttfts.append(u['ttft_ms'] / 1000)
            prompts.append(u.get('last_prompt_tokens'))
    if start and end:
        wall = (end-start)/60
        tt = max(ttfts) if ttfts else -1
        pt = max(prompts) if prompts else -1
        print(f'{os.path.basename(f)} wall={wall:.1f}m ttft={tt:.0f}s prompt={pt}')
```

## Pitfalls

- **Don't confuse WebUI HTTP latency with agent run time.** Chat/start POST is ~100ms. The 15 minutes is inside the agent run, not the network round-trip.
- **`usage` fields only appear at the `done` event**, once per run. There are no per-turn usage measurements — you cannot see which turn was most expensive.
- **Clarify gaps are wall-clock time, not model time.** A 15-min clarify gap is the user reading and deciding, not the model generating.
- **Cache_hit_percent is per-run, not aggregate** and varies widely between runs with different prompt sizes. Do not average two runs with different profiles.
- **Run journals are ephemeral** — old runs are pruned automatically. Collect evidence while the complaint is current.
- **A 60-min run with a single 3600s gap but no clarify marker** is likely a hung tool call (delegate_task waiting for a subagent, web_extract timing out, etc.), not a model issue. Check the event name at the gap boundary.
- **Session creation latency (session/new >30s) is a separate issue** from per-message latency — it affects the first request but not subsequent messages in the same session.
- **The model in usage.used_model may differ from config** — OpenRouter can route to a fallback or a community variant. Always check used_model, not just config.yaml.
