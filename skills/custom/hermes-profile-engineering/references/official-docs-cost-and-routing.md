# Official Hermes Docs — Cost Optimization & Model Routing (knowledge bank)

Condensed from a live review of https://hermes-agent.nousresearch.com/docs/ (retrieved 2026-08-06,
Hermes v0.19.0). Use the verified URLs below instead of re-discovering them. All `docs/` URLs are
official; the `mintlify.com/NousResearch/hermes-agent/...` mirror is a third-party [COMMUNITY] copy.

## Getting the docs index
- Root `/llms.txt` **404s**; the working index is **`/docs/llms.txt`** (~17 KB) — one line per page with
  stable slugs. `/docs/llms-full.txt` is the full concatenated dump (large).
- The configuration page is huge (~145K chars): when a quote/search hits it, page through the saved
  `web_extract` cache file rather than re-fetching.

## Skills prompt snapshot bloat
- Skills index sits in the **stable cached system-prompt tier**; only name+description (~3k tokens,
  "level 0") are injected — full SKILL.md loads on demand (progressive disclosure).
  `/docs/user-guide/features/skills` §Progressive Disclosure.
- The real lever for a bloated snapshot (e.g. ~9.7K tokens with 100+ skills): drop bundled-skill
  seeding. `hermes profile create NAME --no-skills` (create time), or `hermes skills opt-out`
  / `hermes skills opt-out --remove` (runtime; `--remove` deletes only UNMODIFIED bundled skills).
  Bundled skill catalog ~90 skills — most profiles don't need all of them. `/docs/user-guide/features/skills` §Starting with a blank slate.
- Measure the fixed per-message cost offline (system prompt + skills index + memory + tool schemas)
  with **`hermes prompt-size`** — runs without a provider. Beyond that, `/usage` (per-session) and
  `/insights` (30-day). Docs: `/docs/guides/tips` §Performance & Cost.

## Disabling unused toolsets / skills
- Global one-switch toolset removal across CLI AND every gateway platform: **`agent.disabled_toolsets`**
  (`/docs/user-guide/configuration` §Global Toolset Disable). Supersedes editing `platform_toolsets`
  row-by-row. Empty list = no-op.
- Tool/skill changes only take effect on `/reset` (new session) — never mid-conversation, to preserve
  the prompt cache. Memory changes likewise don't appear until the next session.

## Compression & prompt caching
- **Dual system** (`/docs/developer-guide/context-compression-and-caching`):
  agent ContextCompressor fires at `compression.threshold` (default 0.50); gateway session hygiene is a
  85%-of-context safety net. `target_ratio` (0.20) = fraction of threshold kept as tail;
  `protect_last_n` (20), `min_tail_user_messages` (1), `in_place: true` (compacts on the same session id).
- `compression.model_thresholds` = per-model threshold overrides (substring match, longest key wins);
  small-context models floored at 0.75 (raise-only).
- **Prompt caching:** auto-enabled for Claude (native or OpenRouter), `prompt_caching.cache_ttl` "5m"/"1h".
  **Cache is keyed to model+account** → any `/model` switch, automatic fallback, or credential-pool
  rotation forces the next turn to re-read the whole conversation at full input price. On long sessions
  the one-time re-read can dwarf the per-token model difference. Docs: `/docs/guides/tips` §Don't Break the Prompt Cache.
- `prompt_size`/`/compress`/`/usage` are the cost-management workflow.

## Model routing & reasoning_effort
- **`smart_model_routing`** routes short/simple turns (`max_simple_chars` 160, `max_simple_words` 28) to a
  `cheap_model` (e.g. `google/gemini-2.5-flash`). **Disabled by default.** IMPORTANT GOTCHA: it is NOT
  documented on the current `/docs/user-guide/configuration` page — it lives in the official repo's
  `cli-config.yaml.example` and the mintlify [COMMUNITY] mirror. Treat config-opts docs there as the
  reference until the page catches up.
- **`agent.reasoning_effort`** (none/minimal/low/medium/high/xhigh/max/ultra; default medium); per-model
  `agent.reasoning_overrides` (keyed by `provider/model` or bare name); runtime `/reasoning [level] --global`.
  Adaptive-thinking models (Claude 4.6+/Fable/Mythos over OpenRouter) ignore `reasoning.effort`; Hermes
  transparently maps the knob to OpenRouter `verbosity`. `/docs/user-guide/configuration` §Reasoning Effort.
- **Per-auxiliary reasoning_effort:** `auxiliary.<task>.reasoning_effort` sets thinking per side-job —
  run `compression` at `low`, `vision` at `none` to cut cost on an expensive main model. Applies to every
  aux block across all wire formats.
- **Auxiliary model slots (11):** title, vision, compression, approval, web-extract, skills-hub, MCP,
  triage-specifier, kanban-decomposer, profile-describer, curator. Default all `auto` (= main model).
  Override cheap-flash per task. `/docs/user-guide/configuring-models` §Common override patterns.
- **Delegation model override:** `delegation.model`/`provider`; concurrency `max_concurrent_children` (3),
  `max_iterations` (50), `child_timeout_seconds` (0=off, opt-in hard cap), `max_spawn_depth`.
  `/docs/user-guide/features/delegation` §Model Override / §Configuration.
- **Provider routing** (OpenRouter/Nous only): `provider_routing.sort|only|ignore|order|require_parameters|data_collection`.
  Best-practice: `data_collection: "deny"` + `require_parameters: true`. `/docs/user-guide/features/provider-routing`.

## Profile management
- `/docs/user-guide/profiles`. Never point two agents at one profile (memory compounding). Add
  `--description "..."` / `hermes profile describe` — required for kanban orchestrator routing.
- Cloning: `--clone` (config+skills+SOUL, fresh memory), `--clone-all` (full snapshot; excludes
  `state.db`/sessions → use `hermes profile export`/`hermes backup` for history).
- **Override precedence:** CLI args → `config.yaml` → `.env` → built-in defaults; `config.yaml` wins for
  non-secrets. Secrets → `.env`. `/docs/user-guide/configuration` §Configuration Precedence.
- Model changes apply to new sessions only (gateway: new session; restart gateway to force). Changing the
  main model inside a session always resets the cache — deliberate.

## Security
- **Approvals:** `approvals.mode` smart|manual|off (default smart = aux-LLM risk scoring); `approvals.deny`
  (user glob rules, checked before yolo/off); hardline blocklist is un-overridable; `approvals.cron_mode`
  deny|approve; `approvals.timeout` 300. `/docs/user-guide/security` §Dangerous Command Approval.
  Tirith pre-exec scanning + context-file injection protection on the same page.
- **Redaction:** `security.redact_secrets` on by default (restart-required to toggle); `privacy.redact_pii`
  (gateway user-ID/phone hashing) off by default — `/docs/user-guide/security`.
- `.env` vs config: `hermes config set KEY VAL` auto-routes secrets→`.env`, settings→`config.yaml`. Never
  hand-edit `config.yaml` (stray indent breaks the live gateway).

## Memory backends (Honcho)
- `/docs/user-guide/features/honcho` + `/docs/user-guide/features/memory-providers`. Config in
  `$HERMES_HOME/honcho.json` or `~/.honcho/config.json`. Cost knobs: `contextCadence`(1),
  `dialecticCadence`(2), `dialecticDepth`(1–3), `contextTokens` (cap auto-injected context!), base
  `dialecticReasoningLevel` 'low', `recallMode` hybrid|context|tools — `tools` = zero auto-injection token
  cost (model calls explicitly). Per-profile `aiPeer`/`workspace`; `hermes honcho sync` backfills peers.

## Cron hygiene
- `/docs/user-guide/features/cron`. **Model drift guard** (default on): unpinned jobs fail closed when the
  global default changes; use per-job pin → `cron.model` fleet default to route cron spend deliberately;
  `cron.model_drift_guard: false` to disable. `approvals.cron_mode: deny` default. Jobs can't create cron
  (runaway-loop guard); 3-min hard interrupt/run; `.tick.lock` dedup. Use `cronjob`/`/cron`, never edit
  `jobs.json`. `no_agent=true` script-only mode = zero LLM cost for pure automation.
