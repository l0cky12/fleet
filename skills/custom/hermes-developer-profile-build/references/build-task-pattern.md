# Build-Task Pattern — concrete recipe (from Vista + Forge builds)

Canonical workflow proven on the `vista` (frontend) and `forge` (backend)
developer profiles. Use this as the copy-with-modifications template.

## 1. Screw the spec: the review gate is non-negotiable

Liam insists on **reviewing the build-task `.md` before it is dispatched**.
Sequence observed:
1. Grill (one question at a time, each with a recommended answer).
2. Draft `~/Projects/<name>-build-task.md`.
3. **Wait for explicit "dispatch" approval.** Never dispatch on a silent "ok".
4. Only then run hephaestus.

## 2. Pin model slugs from the cache, never guess

Before writing the spec, confirm the exact OpenRouter slugs:

```
search_files pattern='deepseek-v4' path=/home/liam/.hermes/profiles/vista/cache/openrouter_model_metadata.json
```

Real slugs found for Liam (Aug 2026):
- `deepseek/deepseek-v4-flash-0731` (also `deepseek/deepseek-v4-flash-latest`, `...-20260731`)
- `deepseek/deepseek-v4-pro` (also `...-20260423`)
- For a Sonnet-class profile: `anthropic/claude-sonnet-5`; Terra fallback: `openai/gpt-5.6-terra`

Liam set the **Forge** profile's own chain to deepseek flash (default) /
deepseek pro (fallback) — he favors the cheap deepseek chain on new coding
profiles, distinct from Vista's sonnet/terra. Ask per profile; don't assume.

Note the model split: the profile's OWN Hermes model (`model.default` /
`fallback_model`) is independent of the coding-CLI delegation models (Codex →
GPT-5.6 Terra, Claude Code → Sonnet 5). Keep them in separate spec sections.

## 3. .env credential quirk (must be in every spec)

- Copy `OPENROUTER_API_KEY` from `/home/liam/.hermes/profiles/orchestrator/.env`
  — the global `~/.hermes` key is dead/401; the ORCHESTRATOR one is the live key.
- Copy `GITHUB_TOKEN` from `/home/liam/.hermes/profiles/oracle/.env` if present.
- Perms 600, never printed.

## 4. Dispatch command (background + notify)

The dispatch MUST use the `chat` subcommand with non-interactive flags. A bare
`hermes --profile hephaestus "..."` fails immediately with exit code 2
("invalid choice") and runs nothing.

```bash
hermes --profile hephaestus chat -q "Read the file /home/liam/Projects/<name>-build-task.md in FULL and execute the build and validation end-to-end exactly as specified. You are HEPHAESTUS, the create-only profile builder: create the new '<name>' profile only, never modify/disable/delete existing profiles. Report back per the spec's report section with real validation output. Do not print any secret values." -Q
```

Run with `background=true` + `notify_on_complete=true`.

If the user amends a requirement mid-build, kill the process (check first that
no `profiles/<name>/` dir was created yet), update the spec, and re-dispatch.

## 5. Validation gates hephaestus must run and report (real output)

1. `hermes --profile <name> config check`
2. `hermes --profile <name> doctor` (key resolves, not "logged out")
3. One-shot smoke test `<name>` → "Reply with exactly: <NAME>-OK"
4. Confirm `<name>` in `hermes profile list`

## 6. Sibling baseline to mirror

`vista` profile (`/home/liam/.hermes/profiles/vista/`) is the canonical
structural template: `SOUL.md`, `config.yaml` (`_config_version: 33`, toolsets,
`approvals.mode: manual`, `security.redact_secrets: true`,
`security.tirith_enabled: true`), `profile.yaml` with `description_auto: false`,
plus a small `skills/` tree. Forge mirrored it (no browser/vision toolsets;
github + docs MCP; backend got one write-enabled semantic code MCP with a
github+docs fallback if none validates cleanly).
