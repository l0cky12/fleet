# Profile smoke test and Codex model reference

This reference records a verified workflow from the Docker specialist profile task. Treat it as a pattern, not a promise that future installations have the same paths or model catalog.

## Discovery commands

```bash
hermes --version
hermes profile create --help
hermes profile show --help
hermes tools list
hermes skills list
hermes mcp list
hermes config --help
```

If `hermes` is not on `PATH`, inspect the installation and use its real entry point, for example:

```bash
/home/USER/.hermes/hermes-agent/venv/bin/hermes <command>
```

Always verify the path with live output rather than hard-coding it in a reusable skill.

## Lean profile creation

```bash
hermes profile create docker-expert \
  --no-skills --no-alias \
  --description 'Expert in Docker containerization, image creation, Compose, networking, volumes, security, registries, monitoring, and reliable automation.'
```

`--no-skills` created an empty profile with a `.no-bundled-skills` marker; a single local `docker-expertise` skill was then added deliberately.

## Verified model configuration

The installation displayed existing profiles using:

```yaml
model:
  default: gpt-5.6-luna
  provider: openai-codex
agent:
  reasoning_effort: medium
```

`hermes profile show docker-expert` reported `Model: gpt-5.6-luna (openai-codex)`, and a real quiet chat invocation returned successfully. The model slug was taken from Hermes output, not guessed from the phrase “Codex 5.6 Luna.” Future installations must rediscover the exact slug.

For OpenRouter, verify the exact ID and effort metadata from the public catalog before writing config:

```bash
curl -LfsS https://openrouter.ai/api/v1/models -o /tmp/openrouter-models.json
python3 - <<'PY'
import json
m = next(x for x in json.load(open('/tmp/openrouter-models.json'))['data']
         if x['id'] == 'PROVIDER/EXACT-MODEL')
print(m['id'], m.get('supported_parameters'), m.get('reasoning'))
PY
```

Do not infer a low/minimal effort from a model name. If the requested effort is not in `reasoning.supported_efforts`, either use a verified supported fallback or, when the user explicitly requires the serialized requested value, keep it with a clearly reported compatibility risk. A missing provider key should be reported as a smoke-test credential blocker after configuration checks, never as proof that profile construction failed.

## Scoped validation

```bash
hermes -p docker-expert profile show docker-expert
hermes -p docker-expert skills list --enabled-only
hermes -p docker-expert mcp list
hermes -p docker-expert tools list
hermes -p docker-expert config check
hermes -p docker-expert doctor
hermes -p docker-expert chat -Q -s docker-expertise \
  -q 'Using the loaded Docker skill, reply exactly: docker skill loaded'
```

Expected invariants are: the profile reports the intended provider/model, only the intentional skill is enabled, MCP reports no servers unless one was deliberately configured, the toolset list is a narrow allowlist, config validation succeeds, and the smoke test exits zero. Doctor may still report optional credential/binary warnings; report those separately instead of treating them as profile-creation failure.
