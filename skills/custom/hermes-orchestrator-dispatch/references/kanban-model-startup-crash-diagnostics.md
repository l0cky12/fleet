# Kanban task model-startup crash diagnostics (invalid_params)

## When to use

A kanban-dispatched worker crashes at model-connection startup with the message
"couldn't start the model connection: invalid_params" — not a 401 auth failure,
not a protocol violation. The credential resolves, but Hermes rejects the model
request before it reaches the API.

## Diagnostic workflow

### 1. Read the crash

`kanban_show` shows `status: blocked` with run events recording the error.
The dispatcher's automated recovery (retry × N) has already been exhausted.

### 2. Inspect the profile config

Read the failing profile's `config.yaml` for:

- `model.default` / `model.provider` — primary model+provider
- `agent.reasoning_effort` — may trigger parameter rejection if the model doesn't
  support it on that provider's routing
- `fallback_model` — secondary model if primary fails
- Missing `base_url` or `supports_vision` fields that a working profile sets

Compare against a KNOWN-WORKING profile (e.g. orchestrator). Common diffs:

| Difference | Likely outcome |
|-----------|---------------|
| Orchestrator has `base_url`, failing profile doesn't | Usually harmless — OpenRouter uses default endpoint. Not the root cause. |
| Orchestrator has `supports_vision: true` | Irrelevant — non-vision startup doesn't need it. |
| Failing profile has `reasoning_effort` that working profile lacks | **Possible cause** — test via direct API call with and without this param. |
| Model slug different (e.g. deepseek-v4-flash vs glm-5.3-flash) | **Likely cause** — the slug may route through a provider-specific pipeline. Test directly. |

### 3. Run `hermes doctor` for the profile

Before API tests, check if the config passes Hermes' own validation:

```bash
# Find the hermes binary first (it may not be on PATH — find it via `which hermes` or `find / -maxdepth 4 -name "hermes" -type f`)
hermes doctor --profile <profile_name>
```

A passing doctor (every profile marked ✓) means the config, model slug, and credential
source are valid from Hermes' perspective. The failure is in the runtime execution
layer, not the static config.

### 3a. Test the profile directly — outside the kanban lifecycle

This is the **critical diagnostic step** that isolates the failure: test whether the
profile can start a model connection at all when invoked directly, bypassing the
kanban worker environment entirely.

```bash
hermes -z "say hi" --profile <profile_name>
```

- **Success** (returns a response) → the profile, model, credential, and API all work
  correctly. The failure is **kanban-worker-environment-specific**: the kanban worker
  process inherits a different PATH, HOME, or env context than the orchestrator's shell.
  Skip to §7 (structural failure; reroute alternatives).

- **Same `invalid_params` error** → the profile itself cannot connect to the model,
  even outside kanban. The root cause is in the profile config or API interaction.
  Proceed with API tests below.

**Why this step exists independently of the API test:**
- A direct curl to the API (§3b) tests the MODEL-API path in isolation but doesn't
  exercise Hermes' own request construction, credential sourcing, or parameter
  serialization for the specific profile.
- A `hermes -z` test exercises EVERYTHING the kanban worker would do except the
  worker's environment — profile config loading, model resolution, credential pool
  resolution, tool construction, streaming initiation.
- The distinction between "profile works" and "kanban worker works" is the key
  insight for routing: if the profile works but kanban doesn't, the solution is to
  route around the kanban spawn path, not to fix the model or profile config.
- **Preflight the target profile's config.yaml for `kanban_mode` before using `-z`:**
  a profile with `kanban_mode: true` routes `-z` back through the kanban lifecycle,
  which defeats the bypass purpose. If the target has kanban_mode on, use
  `delegate_task` subagents instead (they bypass the kanban spawn path).

### 3b. Test the API directly (bypass Hermes framework)

Source the API key from `~/.hermes/.env` and test with curl. This proves whether
the model, key, and params are valid independently of Hermes' internal request
construction.

**Before testing the API, check your model cache staleness.** The profile caches
the available model list at `provider_models_cache.json` and `models_dev_cache.json`.
A cache from months ago may list a model that has been deprecated or renamed:

```bash
python3 -c "import json,time; d=json.load(open('/home/hermeswebui/.hermes/profiles/oracle/provider_models_cache.json')); ts=d.get('openrouter',{}).get('at',0); print('cache age:', int(time.time()-ts)//86460, 'days')
```

The cache is advisory — the live catalog is the authoritative source.

```bash
KEY=$(grep "^OPENROUTER_API_KEY=" ~/.hermes/.env | cut -d= -f2)
MODEL="deepseek/deepseek-v4-flash"

# Test A — model existence in live catalog
curl -s https://openrouter.ai/api/v1/models -H "Authorization: Bearer $KEY" |
python3 -c "import json,sys; ids=[m['id'] for m in json.load(sys.stdin).get('data',[])]; print('exists:', '$MODEL' in ids); print('close:', [i for i in ids if 'deepseek' in i and 'flash' in i][:5])"

# Test B — streaming (what workers use)
curl -s https://openrouter.ai/api/v1/chat/completions \
  -H "Authorization: Bearer $KEY" -H "Content-Type: application/json" \
  -d '{"model":"'$MODEL'","messages":[{"role":"user","content":"hi"}],"max_tokens":5,"stream":true}' | head -3

# Test C — with reasoning_effort (mirroring profile config)
curl -s https://openrouter.ai/api/v1/chat/completions \
  -H "Authorization: Bearer $KEY" -H "Content-Type: application/json" \
  -d '{"model":"'$MODEL'","messages":[{"role":"user","content":"hi"}],"reasoning_effort":"low","max_tokens":5}' |
python3 -c "import json,sys; d=json.load(sys.stdin); print('error:', d.get('error'))"
```

If ALL three tests succeed, the API is healthy — the model exists, the key works,
streaming works, and the profile's params are accepted.

### 4. Classify after API confirmation

| Finding | Likely root cause | Action |
|---------|------------------|--------|
| API works, Hermes fails | Tooling/PATH issue or Hermes internal request-construction mismatch | Unblock the task to trigger a fresh spawn |
| API model not found | Model deprecated or renamed since the profile's cache was last refreshed | Update `provider_models_cache.json` or switch model slug |
| API rejects `reasoning_effort` | Model doesn't support explicit reasoning level on this routing path | Remove or adjust `reasoning_effort` from profile config |
| API 401 | Auth credential pool exhausted (separate from invalid_params) | See `references/orchestrator-dispatch-pitfalls.md` §Auth.json credential pool diagnosis |

### 5. Unblock and requeue (once only)

After confirming the API is healthy:

```bash
# Find the hermes binary first (may not be on PATH)
# On this host: /app/venv/bin/hermes
hermes kanban unblock <task_id>
```

The dispatcher picks up unblocked tasks on its next tick. Check `kanban_list` or
`kanban_show` after ~30-60s to confirm the retry launched.

**Pitfall — unblocking a second time wastes the retry budget:** If the task re-crashes
after an unblock, do NOT unblock again. A second unblock consumes the dispatcher's
automatic retry limit the same way the first run did — it will crash the same number
of times and arrive at the same blocked state. The only scenario where a second
unblock helps is if you also changed the environment (PATH fix, credential change,
model switch) between attempts. Otherwise, a single unblock that re-crashes means
the failure is structural — skip to §6.

If you unblocked before diagnosing (as a first guess), and the retry crashes: run
the diagnostic workflow (§§2–3b) before unblocking again. The `hermes -z --profile`
direct test (§3a) determines immediately whether the profile itself is functional
and whether the fault is in the kanban worker environment.

### 6. If the retry also fails (third time)

Stop unblocking. The failure is structural. Possible causes:

- **OpenRouter provider routing:** The model slug routes through a specific downstream
  provider (e.g. Baidu for deepseek-v4-flash). That provider's endpoint may reject
  Hermes' specific request format (extra headers, stream encoding, tools schema).
  Switch to a different provider via `fallback_model` or pin to a different model.
- **Hermes internal request construction:** The agent framework may send additional
  parameters (`usage: {include: true}`, `site`/`title` headers) that the provider
  rejects. This is an Hermes-level issue that needs debugging via the provider's
  response logs.
- **Credential pool exhaustion that only surfaces on spawn:** The credential resolves
  for your shell session (via `.env`) but the kanban worker environment resolves a
  different value. Compare `secret_fingerprints` across profiles — see
  `references/orchestrator-dispatch-pitfalls.md` §"Auth.json credential pool".

### 7. Reroute alternatives

- Dispatch via `delegate_task` subagent instead of kanban (bypasses the spawn mechanism)
- Use `hermes -z` print-mode with a different profile (see §5b in the orchestrator
  dispatch skill)
- Switch the profile's model to one that routes through a different provider

## Distinction from related patterns

- **§3n (protocol violation):** Worker exits without calling lifecycle hooks.
  Diagnostics: check the run's outcome field, not the model-connection error.
- **Auth.json credential pool (pitfalls ref):** 401 auth rejection where the worker
  never starts. Diagnostics: check `last_status` in auth.json. This reference covers
  `invalid_params` where the credential resolves but the model request is rejected.
- **Transient network error:** A timeout or connection reset at model startup.
  Diagnostics: retry clears it. The same error persisting across retries is not
  transient.
