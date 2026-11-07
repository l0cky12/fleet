---
name: system-diagnostics
description: "Gather state from a running Hermes installation for diagnostics, optimization audits, and troubleshooting. Covers version discovery, config inspection, skills prompt overhead measurement, session tracing, memory state, and toolset enumeration."
version: 1.6.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [diagnostics, hermes-agent, audit, optimization, system-state]
    related_skills: []
---

# System Diagnostics

## When to Use This Skill

Load when the user asks about:
- **Optimization or cost reduction** — "audit my setup", "reduce token costs", "find waste"
- **System health** — "check my config", "is everything set up right"
- **Token/cost diagnosis** — "why is each turn expensive", "how much context am I sending"
- **Latency diagnosis** — "why is each WebUI message slow", "how long does each turn take", "where is the time going"
- **Configuration review** — "show me what I'm running with", "what tools do I have enabled"

Do NOT use for one-off file reads or simple `hermes config` calls — those are faster direct. Use this when the investigation requires cross-referencing multiple sources (config, skills snapshot, logs, memory).

## Version Discovery

When `hermes --version` fails (common for git-installed installations):

```bash
# Git-installed — version is in pyproject.toml
grep '^version = ' ~/.hermes/hermes-agent/pyproject.toml

# Pip-installed:
pip show hermes-agent 2>/dev/null | grep -i version
uv pip show hermes-agent 2>/dev/null | grep -i version
```

## Config Inspection

Read these files in order — each adds information:

**Cross-profile pitfall:** When running under one profile with `HERMES_HOME` set, `hermes config set` writes to the running profile's config regardless of env-var overrides. To modify a different profile's config, directly edit its `config.yaml` via `patch`. See `references/cross-profile-config-modification.md` for the technique and examples.

| File | What it contains |
|------|-----------------|
| `~/.hermes/config.yaml` | Main configuration (model, agent, toolsets, memory, etc.) |
| `~/.hermes/profiles/<profile>/config.yaml` | Profile-specific overrides (takes precedence over home config) |
| `~/.hermes/.env` | Secrets and API keys (redacted in output) |

### Config override hierarchy

Home config → profile config. The profile config merges top-level keys over the home config. Some keys only exist at one level:
- Profile-level: `onboarding`, `platform_toolsets`, `known_plugin_toolsets`, `_config_version`
- Home-level: `fallback_providers`, `privacy`, `goals`, `timezone`, `prefill_messages_file`, `command_allowlist`, `hooks_auto_accept`

When `hermes config set <key> <value>` is run from inside a profile session, it writes to the profile-level config by default. To set a home-level key, use `hermes --profile default config set <key> <value>`. Always check BOTH files when looking for a setting — the profile may have a different value than the home config.

### Key sections to inspect

| Section | What to check |
|---------|--------------|
| `model.*` | Primary model, provider, context_length |
| `agent.reasoning_effort` | `minimal` is good — higher = more token waste on reasoning |
| `agent.max_turns` | Default 60-80. Lower = less tail-chasing |
| `compression.enabled` | If `false`, no context compression happens |
| `memory.memory_char_limit` | Max chars per memory entry |
| `memory.flush_min_turns` | How often memory flushes to DB |
| `tool_output.max_bytes` | Default 50000 — large tool output caps |
| `auxiliary.*` | Per-task model overrides (vision, compression, approval, etc.) |
| `smart_model_routing` | If `false`, you're paying for routing on every call |
| `prompt_caching.cache_ttl` | Cache TTL — affects second-turn savings |
| `moa.*` | Mixture-of-Agents config. If `enabled: true` with no active preset, expensive model references are dead weight. |
| `openrouter.response_cache` | OpenRouter-side caching |
| `delegation.*` | Subagent model — if empty, inherits parent (potentially expensive) |
| `toolsets` / `disabled_toolsets` | Which tools are loaded |
| `skills.disabled` | Skills excluded from prompt injection |
| `platform_toolsets` | Per-platform tool variations |

## Skills Prompt Overhead

The skills prompt snapshot is the **single biggest source of system prompt bloat** in most setups. It's a cached JSON listing every installed skill, injected into every turn.

### Measuring overhead

Read the snapshot file and compute:

```bash
# Path differs per profile:
cat ~/.hermes/profiles/<profile>/.skills_prompt_snapshot.json | python3 -c "
import json, sys
data = json.load(sys.stdin)
skills = data.get('skills', [])
cats = data.get('category_descriptions', {})
total = sum(len(str(s)) for s in skills) + sum(len(str(v)) for v in cats.values())
print(f'Skills in snapshot: {len(skills)}')
print(f'Estimated overhead: ~{total} chars (~{total//4} tokens per turn)')
"
```

**Quick alternative** — find the largest SKILL.md files by disk size. These are the biggest per-turn contributors:

```bash
du -sh ~/.hermes/profiles/<profile>/skills/*/*/SKILL.md 2>/dev/null | sort -rh | head -15
```

Cross-reference against the snapshot's `manifest` section to confirm which skills are actually loaded. A 100K skill file that appears in the manifest adds ~1,500 tokens to every single turn.
```

### Key figures for optimization

| Metric | Typical range | Action threshold |
|--------|--------------|------------------|
| Skills in snapshot | 20-100 | >50 → consider disabling unused skills |
| Overhead chars | 15K-40K | >20K → major waste source |
| Overhead tokens | 4K-10K | >5K → compress or reduce |

## Memory State

Memory settings live in `config.yaml` under the `memory.*` section. Key knobs:

```yaml
memory_char_limit: 2200    # Max per entry — lower = less context waste
user_char_limit: 1375      # User profile size cap
flush_min_turns: 6         # How often memory is persisted
nudge_interval: 10         # How often the agent is reminded about memory
```

Memory contents are stored in the SQLite session DB, not as flat files. Check content via the `memory` tool in-session.

## Gateway Profile Diagnostics — Multi-Instance Topology

When multiple Hermes gateway processes run under different profiles, each platform connects through exactly one gateway instance. Determine which profile handles which platform by cross-referencing gateway state files.

### Finding running gateway instances

```bash
# List all gateway processes with their profile flag
ps aux | grep -E 'hermes.*gateway' | grep -v grep

# Output shows --profile <name> for each, or no flag (= default profile)
# Example:
#   python -m hermes_cli.main --profile prompt-engineer gateway run   # PID 185
#   python -m hermes_cli.main gateway run                             # PID 186 (default)
#   python -m hermes_cli.main --profile orchestrator gateway run      # PID 207841
```

### Per-profile gateway state

Each profile tracks its own platform connections in `gateway_state.json`:

```bash
cat ~/.hermes/profiles/<profile>/gateway_state.json
```

Key fields:
- `pid` — process ID. Cross-reference with `ps aux` output to confirm the process is alive.
- `gateway_state` — `running`, `stopped`, or `restarting`.
- `platforms` — dict of platform name → `{state, error_code, error_message, updated_at}`.
- `hermes_home` — the profile's home directory (confirms which profile's data this file represents).

### Interpreting platform states

| State | Meaning | Action |
|-------|---------|--------|
| `connected` | Platform is live and receiving messages | No action needed |
| `retrying` | Platform failed to connect, will retry | Check `error_message` for cause |
| `fatal` | Platform cannot connect, retries exhausted | Fix the config or stop conflict |
| `disconnected` | Platform was stopped or never started | Check `enabled` in config |

### Common conflict patterns

**Platform token lock** — two gateways cannot share the same platform credential:
```json
"error_message": "Discord bot token already in use (PID 186). Stop the other gateway first."
```

Fix: stop the conflicting gateway process (`kill <PID>`) or configure only one profile to run that platform.

**API server port collision** — multiple gateways can't bind the same port:
```json
"error_message": "Port 8642 already in use. Set platforms.api_server.port in config.yaml to a different value"
```

Fix: assign unique ports per profile, or stop the conflicting gateway.

### Systemd-managed gateways

When gateways are installed as systemd user services, `kill <PID>` alone does NOT work — the service auto-restarts. You must stop and disable the service unit.

**Listing gateway services:**
```bash
systemctl --user list-units --type=service 2>/dev/null | grep hermes-gateway
```

Example output:
```
hermes-gateway-orchestrator.service    loaded active     running
hermes-gateway-prompt-engineer.service loaded active     running
hermes-gateway.service                 loaded activating auto-restart
```

The profile is encoded in the service name:
- `hermes-gateway.service` → default profile
- `hermes-gateway-<name>.service` → profile `<name>`

**Stopping and disabling an unwanted gateway:**
```bash
systemctl --user stop   hermes-gateway-prompt-engineer.service
systemctl --user disable hermes-gateway-prompt-engineer.service
```

**Cleaning up failed state** (the service shows `failed` after being killed while disabled):
```bash
systemctl --user reset-failed hermes-gateway-prompt-engineer.service
```

**Verifying only the desired gateway remains:**
```bash
systemctl --user list-units --type=service 2>/dev/null | grep hermes-gateway
# Expect only: hermes-gateway-<wanted>.service   loaded active running
```

### Gateway restart constraint

You cannot run `hermes gateway restart` or `systemctl --user restart <service>` from inside the gateway's own process tree — the gateway intercepts these to prevent self-SIGTERM. Use `delegate_task` to an isolated subagent, or run from a separate SSH/terminal session. See `references/gateway-restart-pattern.md` for workarounds, service naming conventions, and verification steps.

### Quick diagnostic: which profile handles Matrix/Discord/etc.

```bash
for profile_dir in ~/.hermes/profiles/*/; do
  profile=$(basename "$profile_dir")
  state=$(cat "$profile_dir/gateway_state.json" 2>/dev/null | python3 -c "
import json, sys
try:
    d = json.load(sys.stdin)
    platforms = {p: s.get('state','?') for p,s in d.get('platforms',{}).items()}
    print(f'PID={d.get(\\\"pid\\\")} state={d.get(\\\"gateway_state\\\")} platforms={platforms}')
except: print('no state')
" 2>/dev/null)
  [ -n "$state" ] && echo "$profile: $state"
done
```

This loops all profiles and prints which ones have running gateways and which platforms each owns.

### Distinguishing current from stale state

The `gateway_state.json` may be stale if the process was killed and not restarted. Always cross-reference:
1. `pid` in gateway_state.json is actually running (`ps -p <pid>` succeeds)
2. The process's `--profile` argument matches the profile directory
3. `updated_at` is recent (within minutes, not hours)

## Dashboard vs Serve Troubleshooting

When the browser hits `http://localhost:9119` and shows a JSON error (headless backend response) instead of the login page, `hermes serve` has taken the port meant for `hermes dashboard`. See `references/dashboard-serve-confusion.md` for detection, fixing (kill the serve process, build the web UI, start the dashboard), and the npm-not-installed workaround.

## Async Delegation Evidence Recovery

When a delegated read-only audit appears to remain pending, do not repeat its discovery work immediately. First inspect the delegated task's saved summary under `$HERMES_HOME/cache/delegation/subagent-summary-*.txt` (use the timestamp matching the delegation) and, if needed, its `cache/delegation/live/<delegation-id>/task-*.log` transcript. These artifacts can show that a worker completed while its completion notification was truncated or omitted.

Treat a substantive result that omits the required specialist response contract as **revision-required**, not as approved evidence. Request a formatting-only revision that preserves findings and returns: `task_id`, `status`, `summary`, `deliverables`, `evidence`, `validation`, `risks`, `unresolved_items`, and `recommended_next_step`. This prevents duplicated read-only collection and keeps audit conclusions traceable.

Do not use live transcript inspection to access secrets: request and report only redacted command summaries, metadata, paths, and non-sensitive status.

## Gateway Logs & Session Traces

The gateway log contains per-session timing data:

```bash
tail -100 ~/.hermes/profiles/<profile>/logs/gateway.log
```

**Cross-reference pitfall:** The global `~/.hermes/logs/agent.log` only contains logs for the default profile. A gateway started with `--profile <name>` writes to `~/.hermes/profiles/<name>/logs/gateway.log` — always check the profile-specific logs first when troubleshooting a named-profile gateway.

### Matrix adapter troubleshooting

See `references/matrix-gateway-troubleshooting.md` for the complete Matrix debugging workflow covering:
- Verifying adapter connectivity and sync loop health
- Diagnosing Cloudflare 502/520 errors and rate limiting ("Too Many Requests")
- Measuring response time and identifying model provider latency
- Recovery steps (restart, verify, diagnose adapter creation failures)

Look for these patterns:

**Session timing:**
```
response ready: platform=matrix chat=... time=178.5s api_calls=3 response=1938 chars
```
- `time` = wall-clock duration
- `api_calls` = LLM calls made (each = one round of context + generation)
- `response` = total output chars

**Token counts** (in session metadata):
```
last_prompt_tokens: 34931
cache_read_tokens: 0
cache_write_tokens: 0
```
- `last_prompt_tokens` = the prompt size on the most recent call
- Cache hits are zero if caching is misconfigured or context changes each turn

**Per-session session.json:**
```bash
cat ~/.hermes/profiles/<profile>/sessions/sessions.json
```
Contains the active session's full metadata.

## WebUI Run Journal Latency Diagnostics

When a WebUI user reports per-message latency of minutes per message, the run journal at `~/.hermes/webui/sessions/_run_journal/<session_id>/<run_id>.jsonl` contains per-message event timestamps to isolate the bottleneck. Each JSONL file is one agent run from user message through completion; events carry `created_at` timestamps and `payload.usage` (at the `done` event only) with `ttft_ms`, `last_prompt_tokens`, `cache_hit_percent`, `duration_seconds`, and `used_model`.

**Four common bottleneck classes (in order of prevalence):**

1. **Giant per-turn prompt** — the WebUI uses the orchestrator profile (full SOUL.md + ~90 skill descriptions) → 120-170k prompt tokens per turn, of which only ~46% are cache-hit. Prefill costs 26-200s TTFT on OpenRouter.
2. **High turn count** — `max_turns: 60` + `reasoning_effort: high` means one user message triggers 30-60 agent turns, each re-paying prefill.
3. **Clarify gate waits** — the agent asks clarifying questions with a 3600s timeout. A single clarify can silently add 15-60 min of wall-clock time.
4. **Provider prefill slowness** — `z-ai/glm-5.3-flash` on OpenRouter shows 26s typical TTFT at 167k tokens, with outliers at 200s. Container network adds 4-64s for provider catalog rebuild during session creation.

See `references/webui-run-journal-latency.md` for the complete measurement procedure, Python analysis script template, and bottleneck classification table.

## Agent Log

```bash
tail -100 ~/.hermes/profiles/<profile>/logs/agent.log
```

Useful for:
- Plugin discovery count (53 found, 46 enabled = a lot of plugin overhead)
- Tirith security checks
- Gateway connection status
- Startup diagnostics

## Toolsets

Tools are defined per-platform in `config.yaml`:

```yaml
platform_toolsets:
  cli: [clarify, context_engine, cronjob, delegation, file, ...]
  matrix: [browser, clarify, code_execution, cronjob, delegation, ...]
```

Check for:
- **Expensive toolsets** per platform — browser, code_execution, vision, image_gen, video, delegation all add tool schemas to every API call
- **Unnecessary platform duplication** — if CLI and Matrix both load `browser` but you never use it from CLI
- **Disabled toolsets** — check that you're only carrying what you use

### Per-platform tool disable

Use `hermes tools disable <name>` to disable a toolset for the current platform. The change takes effect on `/reset` (new session). Example: `hermes tools disable browser` removes 8+ browser tool schemas from every prompt. Reverse with `hermes tools enable <name>`.

Note: `hermes tools` is platform-aware — disabling a tool from the matrix session only affects that platform. CLI and other gateways are unaffected.

### Toolset capability tracing

When a tool or capability (e.g., `vision`, `browser`, `image_gen`) isn't available in a session despite being documented, trace through these config layers in order:

1. **Profile-level `toolsets` whitelist** — the primary gate. If `toolsets: ["hermes-cli", "kanban"]` in the profile's `config.yaml`, only those toolset names produce visible tools. A capability's toolset name (e.g., `vision`) must be listed here.
2. **Home-level `toolsets`** — same field in `~/.hermes/config.yaml`. The profile layer takes precedence; if the profile has no `toolsets` field, the home-level value applies.
3. **`disabled_toolsets`** — secondary gate. Even if the toolset is whitelisted, being in this list disables it.
4. **Platform-level tool lists** — `platform_toolsets: [{vision, ...}]` controls tool availability per platform (discord, matrix). These are **per-platform overrides**, not the session's main tool catalog. A toolset may appear here but still not load if missing from the top-level `toolsets`.
5. **Auxiliary model config** — some capabilities need a dedicated model (e.g., `auxiliary.vision`). Confirm the model slug, provider, and that the slug exists in the provider's model cache. A missing or misconfigured auxiliary model doesn't prevent tool loading, but the tool will fail at invocation time.
6. **`image_input_mode`** — for visual capabilities, `auto` or `manual` controls whether image attachments reach the model. This is relevant only after the toolset itself is confirmed loaded.

The most common root cause: the toolset name simply isn't in the profile's `toolsets` whitelist.

## Profiles

```bash
ls ~/.hermes/profiles/
```

Each profile is independent. Check:
- Does the profile override the model? (check profile config)
- Does the profile have its own skill set?
- Is the profile actually in use?
- When was it last used and for what? (see Profile Usage Reporting below)

### Profile Health & Routing Audit (Three-Level)

When a profile is idle and you need to know **why**, run three levels of diagnostics. Stop at the first level that explains the root cause.

#### Level 1: Profile Description & State Audit

**What it checks:** Does the profile exist? Does it have a proper description? Does it have session history?

For every profile under `~/.hermes/profiles/`, check:

1. **Does `profile.yaml` exist?** If not, the profile is invisible to the kanban decomposer's LLM for meaningful description-matching. It may still receive tasks if name alone matches, but routing is degraded.

2. **Is the description substantive?** Read `description` from `profile.yaml` (or check via `profiles_mod.list_profiles()`). Empty or placeholder descriptions (`'...'`) prevent the decomposer from routing anything beyond bare name matching. Profiles with `description_auto: false` use curated text — that's fine if it's good; `description_auto: true` means the describer generated it.

3. **Does state.db exist?** A missing state.db means the profile has never been launched. A present but empty state.db means the profile launched but never completed a session. A present state.db with sessions means it has been used at least once.

4. **When was the last session?** Query `SELECT started_at, title, message_count, model, end_reason FROM sessions WHERE message_count > 0 ORDER BY started_at DESC LIMIT 1` from the profile's `state.db`. Cross-reference the last user message to see what they asked.

See `references/profile-usage-audit.md` for the complete audit script.

#### Level 2: Kanban Dispatch Audit

If Level 1 shows the profile has sessions but none are kanban-dispatched (or the profile has no kanban runs), check the kanban task dispatch system.

**What it checks:** Did the kanban system ever route work to this profile, and did it succeed?

Query `~/.hermes/kanban.db` — the `task_runs` table records every dispatch attempt per profile:

```python
import sqlite3, time
conn = sqlite3.connect(os.path.expanduser('~/.hermes/kanban.db'))
cur = conn.cursor()

# Per-profile dispatch summary
cur.execute('''
    SELECT profile, COUNT(*),
           SUM(CASE WHEN status = 'done' OR status = 'completed' THEN 1 ELSE 0 END) as succeeded,
           SUM(CASE WHEN status IN ('blocked','crashed','timed_out','reclaimed') THEN 1 ELSE 0 END) as failed,
           MAX(started_at) as last_run
    FROM task_runs
    GROUP BY profile
    ORDER BY COUNT(*) DESC
''')
for row in cur.fetchall():
    profile, total, ok, fail, last = row
    ts = time.strftime('%Y-%m-%d %H:%M', time.localtime(last)) if last else 'never'
    health = 'HEALTHY' if (fail or 0) < (total or 1) * 0.3 else 'TROUBLED'
    print(f'{profile:30} runs={total} ok={ok} fail={fail} last={ts} {health}')
conn.close()
```

A profile with **zero task_runs** has never received a single kanban dispatch. The reason is one of:
- **No matching tasks generated** — the decomposer's LLM picks assignees by description matching. No task's description ever matched this profile's description closely enough.
- **Task types don't align** — e.g., an `azure-infra-engineer` profile won't get work if no triage tasks involve Azure infrastructure.
- **Profile has no description** — missing or placeholder `profile.yaml` means the decomposer sees `(no description; profile named 'name')` and is less likely to route there.

A profile with **a blocked/crashed rate over 30%** has a configuration issue (wrong model, missing credentials, broken tools). Investigate the individual task failures via `SELECT last_failure_error FROM tasks WHERE assignee = ? AND status IN ('blocked','crashed') LIMIT 5`.

#### Level 3: Pipeline Staleness Check

If Levels 1 and 2 show no profiles are getting dispatched, the entire kanban pipeline may be stalled.

**What it checks:** Is the pipeline producing new tasks at all?

```python
conn = sqlite3.connect(os.path.expanduser('~/.hermes/kanban.db'))
cur = conn.cursor()

# When was the last task created and run?
cur.execute('SELECT MAX(created_at) FROM tasks')
last_created = cur.fetchone()[0]
cur.execute('SELECT MAX(started_at) FROM task_runs')
last_run = cur.fetchone()[0]

# How many open tasks exist?
cur.execute("SELECT COUNT(*) FROM tasks WHERE status NOT IN ('done','cancelled','archived')")
open_tasks = cur.fetchone()[0]

print(f"Last task created: {time.strftime('%Y-%m-%d %H:%M', time.localtime(last_created)) if last_created else 'never'}")
print(f"Last task run:      {time.strftime('%Y-%m-%d %H:%M', time.localtime(last_run)) if last_run else 'never'}")
print(f"Open tasks:         {open_tasks}")
conn.close()
```

If the last task was days ago and open tasks = 0, the pipeline is **dry**. No triage = no decomposition = no dispatch to profiles. The fix is to add new triage items or goals that match the idle profiles' descriptions.

#### Root Cause Summary Table

| Finding | Meaning | Fix |
|---------|---------|-----|
| Profile has zero sessions | Never launched | Remove or launch it |
| Profile has zero kanban runs | No task matched its description | Generate tasks in its domain, or improve its description |
| Profile has high block/crash rate (>30%) | Config issue | Check model, credentials, tools |
| Pipeline is dry (0 open tasks, 7+ days idle) | No new work being created | Add triage goals |
| Missing `profile.yaml` | Invisible to describer | Create profile.yaml with good description |
| `desc='...'` placeholder | Broken description | Re-generate or write proper description |
| Profile description doesn't match task types | Description mismatch | Broaden or clarify the description to match task domains |

#### Pitfalls

- `task_runs` profile names may differ from `tasks` assignee names. A task assigned to `code-review` (old name) may show as profile `code-reviewer` (new name) in runs. Always check the kanban DB first, not the profile directory.
- A profile with `description_auto: true` has a LLM-generated description. These are fine — the key question is whether the description is accurate and matches task types. If it's stale (profile's skills changed), regenerate it: `hermes profile describe <name> --auto --overwrite`
- The `kanban.auto_decompose_per_tick` config (default: 3) limits how many triage items get decomposed per dispatch cycle. If the board has 50 triage items, only the 3 oldest are processed each tick.
- Profiles that existed but were deleted (like `grace-hopper`, `richard-frynman`) still appear in `task_runs` history with blocked/crashed statuses from their failed runs.
- `profile_name` column exists in the shared `~/.hermes/state.db` (shared across profiles) — but this DB only contains sessions for profiles that were running **via this gateway instance**. Profiles that run behind their own gateway have their own isolated `state.db`.
- Profiles with no sessions have a `state.db` that exists but is empty (no rows in `sessions`). Profiles that have never been launched have **no `state.db` at all**.
- `started_at` is a Unix timestamp (float). Convert with `time.localtime(started)`.
- Session titles default to `(untitled)` — check the `title` column and fall back to the first user message for meaning.
- Kanban task IDs expire from the kanban DB after completion. A `work kanban task t_XXXXXXX` message with no matching row in `kanban.db` means the task was purged (done + pruned) but the session metadata remains.

See `references/profile-usage-audit.md` for the complete profile usage audit script and `references/kanban-routing-diagnostics.md` for the full kanban dispatch analysis, common failure patterns, and worked examples.

For a full **usage-distribution / 80-20 report** (per-profile sessions + messages + distinct models + last-used + recent titles, kanban dispatch success/fail, gateway timing aggregation, ranked cumulative usage), see `references/usage-distribution-report.md`. Two pitfalls there are easy to miss: older `state.db` files lack the `last_activity_at` column (detect columns via `PRAGMA table_info(sessions)` before querying), and kanban `task_runs` per-profile counts must be aggregated in a single `GROUP BY profile,status` pass — accumulating `SUM(CASE...)` across multiple loops yields impossible numbers like `success > total`.

## System Prompt Size Budget

When estimating per-turn cost, account for four components:

| Component | Typical tokens | Variable? |
|-----------|---------------|-----------|
| Identity + rules | 2,000-3,000 | Stable across turns |
| Skills snapshot | 5,000-8,000 | Stable across turns — biggest lever |
| Memory injection | 0-1,000 | Grows with use |
| Platform context | 100-500 | Per-session metadata |

**Total system prompt: 7,000-12,000 tokens per turn**, before any conversation history, tool output, or user message.

## Per-Session Cost Breakdown

To estimate cost per conversation turn:

1. **System prompt** — 7K-12K tokens (always paid on first turn, cached on subsequent)
2. **Conversation history** — accumulates turn by turn
3. **User message** — varies
4. **Tool schemas** — added to every LLM call (schema cost)
5. **Tool outputs** — written back into context; capped by `tool_output.max_bytes`
6. **LLM response** — varies by model and task complexity

## Common Diagnostic Questions

| Question | Data to collect |
|----------|----------------|
| "Why are my sessions expensive?" | Check last_prompt_tokens, skills snapshot size, compression status, model pricing |
| "Is compression working?" | Check `compression.enabled` in config |
| "Am I using the right model for each task?" | Check `auxiliary.*` assignments and `smart_model_routing` |
| "Are tool outputs bloating context?" | Check `tool_output.max_bytes` and look for large tool returns in logs |
| "Is memory growing too large?" | Check `memory_char_limit` and `user_char_limit` |
| "Are there too many skills?" | Check skills snapshot for count and overhead |

## Verification Checklist

- [ ] Hermes version and install method identified
- [ ] Primary model + provider + reasoning effort recorded
- [ ] All auxiliary model assignments inspected
- [ ] Skills snapshot measured (count + char/token overhead)
- [ ] Memory settings (enabled, limits, flush interval)
- [ ] Compression status confirmed
- [ ] Tool output limits checked
- [ ] Tool loop guardrail thresholds reviewed
- [ ] Delegation model and limits examined
- [ ] Smart model routing status checked
- [ ] Prompt caching TTL confirmed
- [ ] Gateway status (connected/failed platforms)
- [ ] Session trace with at least one token count datapoint
- [ ] Cost tracking status (known/unknown)

### Token Economics Audit Methodology

When the user asks for a concrete optimization plan (not just diagnostics), produce the 8-deliverable structure below. This is a class of analysis that goes beyond data collection into actionable recommendations.

### Profile Model and Reasoning Optimization Audit

When the user asks to audit individual profiles for model selection, reasoning-effort optimization, or cost-performance tradeoffs — distinct from the system-level token economics audit above — use this methodology. System-level optimization looks at prompt overhead, tool schemas, and compression. Profile-level optimization evaluates whether each profile's model and reasoning level match its task complexity.

#### Scope Gate

This methodology applies when the user explicitly asks about **individual profiles**, **model assignments**, **reasoning levels**, or **cost-performance tradeoffs by profile**. It does NOT replace the system-level token economics audit — use both when the user says "audit my setup." Start with the system-level audit for the biggest wins (skills snapshot, compression, tool schemas), then use this profile-level methodology for finer-grained model/reasoning optimization.

#### Workflow

1. **Discover all profiles.** List the profile directories under `~/.hermes/profiles/` and any source-profile repository (e.g. `~/Resource/hermes/`). Read each profile's `config.yaml` and `profile.yaml` or `SOUL.md` for task description.

2. **Classify each profile's task category.** Use one of:
   - Simple classification or routing
   - Extraction or summarization
   - Rewriting or formatting
   - General question answering
   - Research
   - Coding
   - Debugging
   - Mathematical reasoning
   - Planning
   - Tool use
   - Multi-step automation
   - Long-context analysis
   - High-stakes analysis
   - Creative generation
   - Other

3. **Evaluate the task's reasoning demands** across these dimensions:

   | Dimension | What to assess |
   |-----------|---------------|
   | Reasoning steps | How many sequential logical steps does a typical task require? |
   | Ambiguity | How much interpretation or disambiguation is needed? |
   | Planning need | Does the task require advance decomposition or sequencing? |
   | Alternative comparison | Does the task require weighing tradeoffs between options? |
   | Fact verification | Must claims be cross-checked against external sources? |
   | Tool use | How many tool calls, and how complex are their parameters? |
   | Mistake detection | How hard is it to detect an error in the output? |
   | Error consequences | What happens if the output is wrong? (Low = annoyance; High = data loss, security breach) |
   | Context length | How much context does the model need to hold? |
   | Output precision | Does the output need exact formatting, schema compliance, or zero errors? |
   | Task frequency | How often is this profile used? (Daily = more cost-sensitive; Weekly = less) |
   | Cost sensitivity | Is the user cost-conscious for this profile? |
   | Latency sensitivity | Does the user need fast responses for this profile? |

4. **Map the current configuration.** For each profile, record:
   - Current model (exact slug and provider)
   - Current reasoning-effort setting (or note that it's unset)
   - Current fallback models
   - Current max_turns, approvals mode, enabled toolsets

5. **Determine the recommended reasoning level.** Use the model's supported reasoning levels. Map provider-specific names to the common scale:

   | Common Scale | Provider Mappings |
   |-------------|-------------------|
   | None | No extended thinking, non-thinking mode |
   | Minimal | `minimal` (OpenAI Codex), non-thinking mode (DeepSeek) |
   | Low | `low` (OpenAI Codex) |
   | Medium | `medium` (OpenAI Codex, DeepSeek), balanced default |
   | High | `high` (OpenAI Codex, DeepSeek), thinking/reasoning mode |
   | Maximum | `maximum` (OpenAI Codex) |

6. **Apply the cost-performance rule** to judge whether a change is worth it:

   | Expected Quality Gain | Recommendation |
   |----------------------|---------------|
   | < 5% | Usually not worth increasing reasoning |
   | 5% to 10% | Recommend only when cost/latency increases are small |
   | 10% to 20% | Often worth it for important or moderately difficult tasks |
   | > 20% | Usually worth it unless extremely cost-sensitive |
   | Quality loss < 3% from lowering | Consider lowering to save cost |
   | Quality loss > 10% from lowering | Generally keep current level |

7. **Estimate performance change.** Label confidence as:
   - **High confidence** — task profile clearly matches the model's known strengths; the reasoning dimension is well-understood
   - **Medium confidence** — task profile is inferred from SOUL.md; no usage data available
   - **Low confidence** — no task history, ambiguous profile description, or model benchmarks don't match the profile's real work

   Use ranges (e.g. "8%–15%") rather than single numbers. Never claim a precise gain without actual evaluation data.

8. **Estimate cost impact.** Use published model pricing (see `references/model-pricing-reference.md` for current rates). Consider:
   - Higher reasoning generates more hidden thinking tokens (potentially 2-5x output tokens)
   - A cheaper model at higher reasoning may outperform a pricier model at lower reasoning
   - A stronger model at lower reasoning may be more efficient for simple tasks
   - Cache hit rates differ by provider (DeepSeek direct has ~90% cache hit rate)

9. **Evaluate alternative configurations.** For each profile, consider:
   - Current model at current reasoning (baseline)
   - Current model at recommended reasoning
   - Cheaper model at higher reasoning
   - Stronger model at lower reasoning
   - Best-value alternative in the same provider/router

10. **Produce the comparison table.** One row per profile with these columns:

    | Profile | Main Task | Current Model | Current Reasoning | Recommended Model | Recommended Reasoning | Perf Change | Cost Change | Latency Change | Confidence | Rec |

11. **Write the full analysis.** For each profile, include:
    - Profile Name, Purpose, Typical tasks, Current configuration, Task difficulty, Current fit, Recommended configuration, Expected performance change, Expected cost change, Expected latency change, Why this is worth it (or not), Risks and uncertainties

12. **Synthesize recommendations** into five groups:
    - **Best Immediate Changes** — highest benefit, lowest risk (usually reducing over-reasoned profiles)
    - **Keep Unchanged** — already efficient
    - **Reduce Cost** — profiles where reasoning or model strength can be lowered
    - **Increase Quality** — profiles where higher reasoning produces meaningful gains
    - **Requires Testing** — insufficient evidence for a confident recommendation

#### Common Patterns by Profile Type

**Over-reasoned profiles** (frequent finding): These tend to be DevOps/infra profiles running `high` reasoning on a capable model. Most DevOps work is pattern-based (Dockerfiles, Terraform modules, CI configs) — medium reasoning captures nearly all the value. Reducing from `high` to `medium` typically saves 30-40% cost with <5% quality loss.

**Under-reasoned profiles** (less common): Threat detection, security analysis, or complex debugging profiles running on a fast model (V4 Flash) without explicit reasoning. Detection engineering requires reasoning about adversary TTPs and evasion paths — setting `medium` reasoning on V4 Flash typically improves detection quality 8-15% at 40-60% cost increase.

**Well-calibrated profiles**: Security engineers, PowerShell 7 experts, and code reviewers on V4 Pro/Sonnet 4 at `high` or `medium` — these domains genuinely benefit from the reasoning depth for complex analysis.

**Default-reasoning traps**: Profiles with `reasoning_effort` unset default to model-native behavior, which varies by provider and model version. Always set explicit reasoning on every profile to ensure consistent behavior.

#### Current Model Pricing Reference

See `references/model-pricing-reference.md` for current OpenRouter and Codex pricing used in profile audits. Key reference points (as of mid-2026):

| Model | Provider | Input $/1M | Output $/1M | Cache Hit Rate | Notes |
|-------|----------|-----------|------------|---------------|-------|
| deepseek/deepseek-v4-flash | OpenRouter | ~$0.09 | ~$0.18 | 60-80% (varies by provider) | 284B MoE, 13B activated, 1M context |
| deepseek/deepseek-v4-pro | OpenRouter | ~$0.44 | ~$0.87 | ~90% (DeepSeek direct) | 1.6T MoE, 49B activated, 1M context |
| anthropic/claude-sonnet-4 | OpenRouter | ~$3.00 | ~$15.00 | 50-85% | via Vertex/Bedrock |
| gpt-5.6-terra | OpenAI Codex | N/A (OAuth/Codex) | N/A | N/A | Pricing not public; use relative comparisons |

#### Validation Plan Template

When estimates are uncertain, propose a small benchmark:

```markdown
**Benchmark for [profile name]: [current config] → [proposed config]**

1. Create 10-30 representative tasks from the profile's SOUL.md
2. Run each with both current and proposed configuration
3. Evaluate: accuracy, instruction following, completeness, hallucination rate, tool-use success, retries, latency, total cost
4. Use blind scoring where possible
5. Recommend changing production only when the benchmark shows meaningful improvement
```

#### Reporting Format

Write the report as Obsidian-compatible Markdown with YAML frontmatter (date, tags). Use the profile comparison table format above. In the final summary, tag every claim as [CONFIRMED], [INFERRED], or [ASSUMPTION] per the skill's token-economics convention.

#### Pitfalls

- **Don't assume higher reasoning is automatically better.** Many tasks (email writing, scheduling, routing) benefit from speed and naturalness, not chain-of-thought depth.
- **Don't recommend changing models without testing.** Model changes carry higher risk than reasoning-level changes. A reasoning reduction on the same model is reversible and low-risk.
- **Codex pricing is opaque.** GPT-5.6 Terra via OpenAI Codex uses OAuth-based billing. Give cost estimates as relative comparisons (%, or "similar to", "higher than") rather than absolute dollar figures.
- **Profile usage frequency is unknown unless you have gateway logs.** A profile used 10x/day vs 1x/month has very different optimization priority. Flag this as an assumption.
- **Task difficulty is inferred from SOUL.md and profile descriptions.** Without usage logs or task history, label difficulty estimates as [INFERRED].
- **Reasoning-effort field may not exist.** Some profiles don't have `agent.reasoning_effort` set at all. This means the model uses its default behavior, which varies. Always recommend setting it explicitly.
- **DeepSeek thinking vs non-thinking.** V4 Flash and V4 Pro support both modes. The "thinking mode" maps to ~high reasoning. Without explicit `reasoning_effort`, the model may use non-thinking mode by default.
- **Cost of reasoning tokens.** Higher reasoning generates hidden thinking/buffer tokens that aren't shown in the response token count. These can be 2-5x the visible output tokens. Factor this into cost estimates.

#### Applying Changes — Config Editing Patterns

When applying the recommended `reasoning_effort` changes, the config file structure varies by profile. Use `patch` for targeted edits — never `write_file` on the whole config (you'll drop unrelated keys).

**Profile has `agent:` section already:** Add `reasoning_effort` as a new field. Place it after `max_turns` or `tool_use_enforcement` for readability:
```yaml
agent:
  max_turns: 60
  tool_use_enforcement: auto
  reasoning_effort: medium     # add this line
```

**Profile has no `agent:` section at all** (common in minimal configs like debugger, profile-builder, threat-detection-engineer): Must add the entire `agent:` block. Patch the boundary after the `model:` section:
```yaml
model:
  default: deepseek/deepseek-v4-pro
  provider: openrouter
agent:                          # add entire block
  reasoning_effort: medium
terminal:
  backend: local
```

**Setting "none" reasoning** (email writing, simple formatting tasks): Use an empty string. For DeepSeek models, `''` maps to non-thinking mode — do not use `0` or `false`:
```yaml
agent:
  reasoning_effort: ''          # non-thinking mode on DeepSeek
```

**Model swap on the same provider** (e.g., sonnet-4 → v4-pro): Swap `model.default` and `model.provider` together. Reorder `fallback_providers` so the primary model is also first fallback — same-model routing via the same provider avoids cross-provider latency:
```yaml
model:
  default: deepseek/deepseek-v4-pro
  provider: openrouter
fallback_providers:
  - provider: openrouter
    model: deepseek/deepseek-v4-pro     # same-model same-provider = efficient fallback
  - provider: openrouter
    model: google/gemini-3.5-flash
```

**Verification after changes:**
```bash
grep -n "reasoning_effort" /path/to/profile/config.yaml
# Should show exactly one active line (not in delegation:, auxiliary:, or other sub-blocks)
# For the main agent section only — ignore delegation.reasoning_effort and auxiliary.*
```
Always re-read the file after every patch to confirm YAML validity and verify the change landed on the expected line. Run the profile's `config check` after all changes are applied.

### Tagging Convention

Every claim in the output must be tagged:

- **`[CONFIRMED — from your data]`** — the data directly shows this. E.g., "compression.enabled: false" from config.yaml.
- **`[INFERRED — from your config]`** — the data implies this but you had to calculate. E.g., "tool schemas are ~12K-15K tokens" based on schema sizes in the session dump.
- **`[ASSUMPTION — unknown, assumed X]`** — you don't have the data. E.g., "no cost-per-token provided, so savings in tokens only."

### 8-Deliverable Structure

Always produce exactly these 8 sections, numbered:

1. **5 Biggest Token Wasters** — ranked by estimated impact. For each: what's wasted, why, estimated cost, fix.
2. **Quick Wins** — under 15 minutes, no model swap. Specific commands. Zero regression risk.
3. **Replacement System Prompt** — shorter, caching-friendly, deduplicated. Before/after with token counts.
4. **More Efficient Agent-Loop** — max_turns, compression, delegation, tail-chasing prevention.
5. **Concise Memory Policy** — what to store/skip, entry sizes, pruning cadence, batch operations.
6. **Model-Routing Table** — which tasks should use which model. No hypothetical pricing or capabilities.
7. **Tool-Specific Optimization** — expensive calls, output bloat, over-invoked tools, toolset reduction.
8. **Measurement Plan** — before/after protocol, metrics, duration, significance threshold.

### Common Waste Patterns (checklist)

Ordered by typical impact, highest first:

- **Skills snapshot bloat** — 80+ skills loaded, many never used. The skills prompt is ~7K tokens. Check `skills_prompt_snapshot.json` for the manifest size and `skills` array for the rendered content. Largest offenders are usually research/writing/media skills.
- **Tool schema bloat** — browser tools in particular have verbose descriptions (3-5 sentences each). A full browser toolset adds ~9 tools × ~200-400 chars each = ~2K-3K tokens. Disable on platforms where it's not needed.
- **Compression disabled** — `compression.enabled: false`. Conversation history grows unbounded. Enable with `threshold: 0.55`, `target_ratio: 0.25`.
- **System prompt overlap** — SOUL.md and an always-loaded skill duplicate the same content. Check for `always_load: true` in skills that the SOUL.md already covers.
- **MoA enabled but inactive** — `moa.enabled: true` with no active preset. The config still references expensive models (e.g., claude-opus-4.8, gpt-5.5). Set `moa.enabled: false`. Also check `moa.presets.default.enabled`.
- **Same-model approval auxiliary** — `auxiliary.approval` uses the same model as the primary. Every approval call is a redundant API call. Consider `approvals.mode: off` if Tirith + secret redaction are on.
- **Excessive max_turns** — 80 turns for an orchestrator is too many. The orchestrator delegates real work; it should need 3-5 turns per task, not 20-80.
- **Over-provisioned auxiliary models** — Kanban decomposer, title generation, compression don't need strong reasoning models. Use `reasoning_effort: none` or a cheaper variant.
- **Tool loop guardrails too generous** — default hard stops at 5 exact failures, 8 same-tool failures, 5 idempotent no-progress. Lower values reduce tail-chasing.

### Before/After Measurement Protocol

**Baseline (7 days):**
1. Capture config: `hermes config > ~/audit_baseline.txt`
2. For each of the last 5 sessions, run `/usage` in-session and record: total tokens, prompt tokens, completion tokens, turns
3. Check OpenRouter dashboard for 7-day usage trend
4. Key metrics: avg prompt tokens/turn, turns/session, total tokens/session, tool calls/turn

**After fixes (7 days):**
1. Apply all Quick Wins first
2. Apply deeper changes (SOUL.md rewrite, model routing, toolset reduction)
3. Re-measure using the same metrics as baseline
4. Compare

**Significance thresholds:**
- Good: -25% prompt tokens/turn, -25% turns/session, -30% total tokens/session
- Great: -40% prompt tokens/turn, -50% turns/session, -50% total tokens/session

### Token Estimation Formulas

| Component | Estimation |
|-----------|-----------|
| Text to tokens | Divide chars by 4 (rough). For code/markdown, divide by 3.5. |
| Tool schema per tool | ~200-400 chars for name + description + parameter schema. Browser tools are heaviest. |
| Toolset size | 11 toolsets = ~35-45 tools = ~12K-15K tokens in schema overhead |
| Skills snapshot | Sum of `len(str(skill))` for each skill in the snapshot's `skills` array |
| Terminal output cap | 50,000 bytes = ~12,500 tokens |
| File read cap | 100,000 chars default = ~25,000 tokens |
| Browser snapshot | Up to 15,000 chars per page = ~3,750 tokens (truncated) |

### execute_code sandbox pitfall

When using `execute_code` for diagnostics, the sandboxed environment has a different working directory resolution than the terminal. The `~` prefix resolves to the sandbox's temp directory, not the user's home. Always use absolute paths (e.g., `/home/liam/.hermes/...`) instead of `~/.hermes/...` in `execute_code` scripts. Prefer terminal commands for file inspection and `execute_code` only when you need Python processing between tool calls (e.g., parsing JSON, computing totals).

### Terminal workdir pitfall (broken session init)

On hosts where the terminal session's shell init does `cd /workspace` but that directory does not exist, EVERY terminal command — even `pwd` — fails with `line 32: cd: /workspace: No such file or directory` (exit 126). Diagnose with `pwd`; the failure is in the init, not your command. Fix: pass an explicit existing `workdir` (e.g. `workdir="/tmp"`) on the terminal call; the command then runs normally. Do not add a `cd /tmp` prefix to every command when the workdir parameter works — keep commands copy-pasteable for remote use.

### Output Format Rules

- Tag every claim with CONFIRMED/INFERRED/ASSUMPTION
- No hypothetical pricing — if no cost-per-token data, give savings in tokens or %
- No "just use a cheaper model" without stating trade-offs — say what degrades and by how much
- One output per deliverable — numbered and scannable
- If you need more data, say what and why. Don't fill gaps with made-up metrics

## Template Files

- **templates/optimization-audit-prompt.md** — A structured prompt template for requesting a token-cost optimization audit. Each field has a `[FROM: <source>]` annotation so you know exactly where to get the data. Designed to be filled and sent to an optimization-expert agent.

## Related Skills (consider loading alongside)

- `hermes-agent` — configuring and setting up Hermes features (the system being diagnosed). The orchestrator's SOUL.md contains the orchestration lifecycle previously held in `orchestration-methodology`.