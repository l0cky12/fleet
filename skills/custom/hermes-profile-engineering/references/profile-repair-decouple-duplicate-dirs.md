# Repairing an existing specialist profile (duplicate dirs, model drift, lean skills)

Session-specific evidence from repairing the `frontend-engineer` profile. These are
reusable, environment-independent patterns — not one-off task narration.

## Symptom set (what a "broken" profile can look like)

- `profile.yaml` declares a model/provider intent that disagrees with the live `config.yaml`
  (e.g. `profile.yaml` says `codex/gpt-5.6-terra via OpenAI Codex`, `config.yaml` runs
  `deepseek/deepseek-v4-flash`). **The config is what runs; the profile.yaml is metadata.** Fix
  by aligning `config.yaml` to the declared intent — not the reverse.
- A self-referential symlink inside the profile dir (e.g.
  `<profile>/<same-name> -> /some/other/path`).
- Many skills enabled but only 1–2 relevant to the specialist's domain.
- No `AGENTS.md` at the profile top level even though a rich one exists elsewhere.

## Critical check: don't delete a "stray" symlink before resolving it

A symlink that looks like junk can be the profile's only link to a **separate, older profile
directory** that holds the canonical persona. Before removing:

```bash
readlink -f /home/liam/.hermes/profiles/<profile>/<same-name>
# then check whether that target dir EXISTS and contains AGENTS.md / SOUL.md / config.yaml
test -e /home/liam/Resources/.../profiles/<profile> && ls -la "$TARGET"
```

If the target is a real second profile dir:
- **Decouple** the active profile by removing the inner symlink (so the active dir is
  self-contained).
- **Promote** the richer canonical `AGENTS.md` (and `SOUL.md` if materially richer) into the
  active profile top level, rather than leaving the active profile persona-less.
- **Do NOT delete** the older Resources dir — it may be a retained backup. Leave it, decoupled.

## Choosing the dispatch route for the actual repair

Standalone spawned profile processes (`hermes --profile X chat -q ...`) can fail immediately
because **each profile has its own `.env`**; if that profile's stored provider key is absent or
rejected (HTTP 401 "User not found"), the subprocess exits having done nothing. The **reliable
route** in this install is `delegate_task` dispatching the profile-builder role under the
orchestrator's own validated credential env — the subagent inherits the parent's working
credentials and runs the real `hermes config check / profile show` validation.

If you must spawn a standalone profile and its `.env` lacks a key, you can source the parent's
env into the child (`set -a; . ~/.hermes/.env; set +a`) — but this may still hit the profile's
own rejected stored credentials. Prefer `delegate_task`, then **independently verify** the child's
claims by re-reading the config and rerunning checks yourself.

## Lean-skill pruning on an existing profile

Use the profile's existing `skills.disabled` list in `config.yaml` — extend it, don't duplicate.
Never delete skill files from a shared/bundled library other profiles use; only edit the target
profile's own config. Confirm the effective enabled set with
`hermes -p <profile> skills list --source local --enabled-only`.

## Critical detail: the `openai-codex` provider requires `codex_responses` api_mode

When aligning `config.yaml` to a Codex-backed model intent, do **not** carry over the old
provider's `api_mode: chat_completions`. The `openai-codex` provider speaks the OpenAI Responses
API, not Chat Completions. Verified from source: in `hermes_cli/providers.py` the
`"openai-codex"` HermesOverlay declares `transport="codex_responses"`, and
`TRANSPORT_TO_API_MODE` maps that transport to `api_mode: codex_responses`. Setting
`chat_completions` on an `openai-codex` provider routes to the wrong wire protocol and will
fail/400.

Correct target model block for a Codex-backed profile:

```yaml
model:
  default: gpt-5.6-terra       # exact slug — no provider prefix
  provider: openai-codex
  base_url: ''
  api_mode: codex_responses    # required — NOT chat_completions
```

These all set cleanly via the profile-scoped CLI in a single pass, preserving every other key:

```bash
hermes config set model.default gpt-5.6-terra --profile <name>
hermes config set model.provider openai-codex --profile <name>
hermes config set model.base_url '' --profile <name>
hermes config set model.api_mode codex_responses --profile <name>
```

`openai-codex` authenticates via OAuth (`hermes auth add openai-codex`), not a static key. On a
stopped gateway with no stored Codex OAuth credentials, `profile show`/`config check` still
validate the structural fields correctly but the live round-trip cannot be proven without a
running session — report that live-resolution gap separately from config success.

## Validation gates for a repair

- `hermes profile show <profile>` (must reflect the new model/provider + lean skill count)
- `hermes config check --profile <profile>`
- read back `config.yaml` model/provider lines directly (grep)
- confirm the inner symlink is gone (`ls -la`)
- confirm `AGENTS.md` exists at the profile top level
- list enabled vs disabled skills (`hermes -p <profile> skills list` — assert enabled set is
  exactly the frontend/domain-local set and disabled count sums to the full inventory)
