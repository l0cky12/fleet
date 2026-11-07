---
name: cron-maintenance
description: "Use when cron jobs fail: scripts, delivery, schedules."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [cron, jobs, scheduling, maintenance, diagnostics, delivery]
    related_skills: [system-diagnostics]
---

# Cron Job Maintenance

## When to Use This Skill

Load when the user asks about:
- Fixing, repairing, or debugging a cron job that failed
- A cron job that "runs but doesn't deliver" or shows delivery errors
- Setting up or modifying an existing cron job
- Testing a cron job manually
- Why a cron job's last_status shows "error"

Also load proactively when you notice cron jobs with `last_status: error` or non-null `last_delivery_error` in a cron listing — don't wait for the user to notice a silent failure.

## Diagnostic Workflow

### 1. List and Inspect Jobs

```python
cronjob(action='list')
```

Key fields to examine per job:
- **`last_status`** — `ok`, `error`, or `failed`
- **`last_delivery_error`** — if non-null, the script ran but output couldn't be delivered
- **`script`** — filename (no_agent) or empty (agent-based)
- **`no_agent`** — `true` = script-only, `false` = LLM-driven
- **`deliver`** — `origin`, `local`, or platform-specific
- **`last_run_at`** — when did it last attempt execution
- **`schedule`** — cron expression or interval

### 2. Check Script Location

**For no_agent jobs:** The cron system resolves script filenames relative to:

```
~/.hermes/profiles/<current-profile>/scripts/<script-name>
```

Not the shared `~/.hermes/scripts/` directory. If the script was placed in `~/.hermes/scripts/` but not copied to the profile's scripts directory, it won't be found.

**For agent-based jobs:** The prompt is embedded in the cron job config. No script file needed.

### 3. Read the Output Log

Each run saves output to:

```
~/.hermes/profiles/<profile>/cron/output/<job-id>/<timestamp>.md
```

Read the most recent file — it shows what the script actually produced (or the specific error if the script wasn't found).

This log is also the answer to "what did my brief/job say today?" — even when the job FAILED
and never delivered (e.g. `[drift_skip:silent]` model-drift skips produce a FAILED output
file but no delivery). To recover what a job said (or why it said nothing):
1. `cronjob(action='list')` → find the job's `job_id` and `last_status`.
2. `search_files` glob `cron/output/<job-id>/<today's-date>*` under the profile dir.
3. `read_file` the newest match — it contains the prompt, the error (if any), and/or the
   full job output verbatim. Report from the file, never from a delivery assumption.
Note: a drift-skipped job produces NO content at all — say so plainly rather than
paraphrasing what it "would have" said.

**Drift-skip recovery pattern (validated 2026-09-01, morning-brief job):** the user
asks "what did my brief say" → `cronjob(action='list')` shows `last_status: error` →
read the day's output file → it contains `[drift_skip:silent]` with the exact model
pair in the error. The fix is one command:
`hermes cron edit <job-id> --provider <p> --model <current-global-model>`.
Offer to run the job once after pinning so the missed content (e.g. the daily-note
seed that only this job writes) is generated late — but do NOT run it unasked if the
job has side effects like writes to the user's vault.

### 4. Fix Common Failure Modes

| Symptom | Root Cause | Fix |
|---------|-----------|-----|
| `Script not found` | Script file missing from profile scripts dir | Copy or create the script at `~/.hermes/profiles/<profile>/scripts/<name>` |
| `unknown platform 'webui'` | no_agent script tries to deliver to WebUI (not a deliverable platform) | Set `deliver: 'local'` to save output to cron/output/ only |
| `Matrix send failed: Timeout` | Origin was Matrix but Matrix adapter is down or session expired | Switch to `deliver: 'local'` |
| `Script not found` despite file existing | Script may have been placed in `~/.hermes/scripts/` instead of profile-specific path | Copy to `~/.hermes/profiles/<profile>/scripts/` |
| Git push failure: "Repository not found" despite repo existing | gh active account flipped away from repo owner; credential helper only serves the active account | `gh auth status`. See `references/backup-git-scripts.md` § Troubleshooting Git Push Auth Failures |
| Delivery goes to wrong or old platform | Prompt body hard-codes "send to {platform}" — cron `deliver` setting alone does not override instructions inside the prompt | Edit the prompt text to remove hard-coded platform names; set `deliver` to the correct target as the single source of truth |
| Agent returns "no results found" or empty/fabricated output | Agent relied on tools unavailable in the cron environment (web_extract broken, execute_code blocked, curl bot-blocked) | Verify which web-access tools work in the cron session before building the prompt; explicitly instruct the agent which tools to use (web_search) and which to avoid — the prompt is its sole capability guide |
| Tool unavailable in cron session despite working interactively | Cron platform lacks the toolset in `config.yaml`'s `platform_toolsets` — no `cron:` entry exists or it omits the needed toolset | Check `~/../config.yaml` for a `cron:` section under `platform_toolsets`; add one matching the `cli` list (which includes `web`) if absent, then restart gateway |
| Agent runs silently (0-byte output, `last_status: ok`) | Pre-run script produced no stdout — the agent had nothing to act on and replied "OK" | Check the script's standalone output: its stdout is the agent's ONLY context. For pending-queue designs, the script must re-print ALL pending items every tick, not just newly detected ones — items in `processed` are skipped by the detection query |

### 5. Test with a Manual Run

```python
cronjob(action='run', job_id='<id>')
```

Check `executed` and `execution_success` in the response. Then read the output log to verify content.

### 6. Verify Delivery Setting

- **`deliver: 'origin'`** — sends to the platform the job was created from (Matrix, Telegram, CLI, etc.). Works well for agent-based jobs.
- **`deliver: 'local'`** — saves output to `cron/output/<job-id>/` only. **Recommended for no_agent (script-only) jobs** to avoid platform delivery issues.
- Omit `deliver` or set `'origin'` for agent-based jobs that the user wants to see in-chat.

**Rule of thumb: no_agent scripts → local delivery. Agent-based jobs → origin delivery.**

### 7. Update the Job

```python
cronjob(action='update', job_id='<id>', deliver='local')
```

Re-run immediately after fixing to confirm the error is resolved.

### 8. Modify a Job's Prompt Text (when the tool API can't)

The `cronjob(action='update')` tool does not support changing a job's prompt text. Preferred: use the CLI flag directly:

```bash
hermes cron edit <job-id> --prompt 'Your new prompt text here'
```

When the prompt text contains special characters or is large, pass it from a file:

```bash
hermes cron edit <job-id> --prompt "$(cat /tmp/prompt_file.txt)"
```

Fallback (when CLI is unavailable or the flag doesn't support the needed change): edit `jobs.json` directly:

```bash
python3 -c "
import json
p='/home/hermeswebui/.hermes/profiles/<your-profile>/cron/jobs.json'
j=json.load(open(p))
jobs=j['jobs'] if isinstance(j,dict) and 'jobs' in j else j
for t in jobs:
    if t['id']=='<job-id>':
        t['prompt']=t['prompt'].replace('<old-text>','<replacement>')
json.dump(j,open(p,'w'),indent=2,ensure_ascii=False)
print('patched')
"
```

**Note:** The CLI `--prompt` flag replaces the entire prompt text, not a substring. Use the `--prompt` flag when you have the full replacement text ready; use the `jobs.json` edit when you only need a find-and-replace within the existing prompt.

```bash
python3 -c "
import json
p='/home/hermeswebui/.hermes/profiles/<your-profile>/cron/jobs.json'
j=json.load(open(p))
jobs=j['jobs'] if isinstance(j,dict) and 'jobs' in j else j
for t in jobs:
    if t['id']=='<job-id>':
        t['prompt']=t['prompt'].replace('<old-text>','<replacement>')
json.dump(j,open(p,'w'),indent=2,ensure_ascii=False)
print('patched')
"
```

**Rules to follow during prompt editing:**

1. **Use replace() for targeted edits.** Replace a step header or sentence — don't reconstruct the entire prompt unless the old text is gone. Anchor on unique text like `"7. OUTPUT FORMAT"` or a step number.
2. **Update the output format section too.** If you add a data-collection step, add its header line to the output template in the same pass or the job will collect data then never display it.
3. **Verify** by re-reading the prompt from disk afterwards — print `t['prompt'][-500:]` to confirm the replacement landed and didn't duplicate.
4. **Mind the workdir.** The session cwd may fail if it points to a non-existent path (e.g. `/home/liam` on the gateway). Set `workdir: '/tmp'` on the terminal call, or use absolute paths in the Python script itself.
5. **Pitfall: replace_all vs unique match.** Use `replace()` (single occurrence) when the old text appears once. If it repeats (e.g. a band name appears in multiple steps), use `replace()` with unique surrounding context like the step number or header, or use `replace_all=True` only when you're certain every occurrence should change.
6. **Pitfall: prompt grows unbounded.** Each edit appends to the existing prompt. Remove the old text during replacement rather than retraining the job to do both old and new things — the job runs on a fixed budget, and duplicated steps silently steal turns from the content the user actually wants.

## Delivering to the Desktop App Chat

The desktop app is not a named delivery platform (no `deliver: 'desktop'`), but deliveries reach it two ways:

- **`deliver: 'origin'`** — when the job is created from a desktop-app chat, `origin` resolves at create time to *that exact conversation*; the agent's final response posts back into the desktop chat automatically. No extra config.
- **`deliver: 'bot-chat'` / `'bot-chat:<profile>'`** — injects output as a real message into a profile's canonical Bot Chat session (visible in the desktop app). Use when the job was created outside the desktop chat or output should be processed by a profile, not just posted. Bare `bot-chat` targets the job's own profile; `bot-chat:<profile>` must exist per `hermes profile list` (same machine only). Each delivery costs the target bot a full agent turn — mind schedule frequency. Composes with other targets but is never included in `all`.

Desktop-delivery job checklist:
- Jobs run in a fresh session with no chat history — the prompt must be fully self-contained (paths, exact commands, output format).
- **Git branch names are case-sensitive on Linux** — if the prompt references a branch (`git log Dev --oneline`), verify the actual name first. `git branch --list <name>` returns nothing on case mismatch; use `git rev-parse --abbrev-ref HEAD` (checked-out branch) or `git branch --all` to discover the exact spelling. Never assume the branch name casing matches what the user said or the repo README shows — check from the repo itself.
- Set `attach_to_session: true` on conversational/recurring jobs so the delivered message is continuable (user can reply and the agent has the brief in context). Default off; use for briefings, not fire-and-forget alerts.
- Pin model/provider on recurring jobs (`hermes cron edit <id> --model <m> --provider <p>`) — unpinned jobs follow the global model and fail-closed (skip silently) after a global model switch.
- `cron.model_drift_guard` (default on) is what blocks unpinned jobs after a global model change; disable only deliberately.

## "Message me in the desktop app" jobs — what is and isn't possible

Recurring briefings (morning digest, daily status) delivered to the desktop app are a validated pattern (`deliver: 'origin'` + `attach_to_session: true`, created from a desktop-app chat). Key user-facing facts to state up front:

- **The job fires on the gateway regardless of the user's PCs being off** — no session must be open, nothing to start manually. Deliveries wait in the session store until the user opens the app.
- **`origin` resolves to the exact chat that created the job, forever.** Use this deliberately: if the user wants a dedicated "Morning Brief"-style session that accumulates one delivery per day, create the job from a fresh empty chat. If they want it in their main working chat, create it there. Ask which they prefer before creating recurring delivery jobs.
- **Cron cannot mint a brand-new standalone chat session in the desktop app's session list.** Delivery targets are existing surfaces only (origin chat, bot-chat, external platforms). If the user asks for "a new chat per delivery", explain this and offer `origin`-into-a-dedicated-chat as the equivalent. Don't fabricate a mechanism.
- **Always offer a test fire** (`cronjob(action='run', job_id=...)`) before the first scheduled run, then independently verify artifacts (read the daily-note file, output log) rather than trusting the job's own report.
- Push notification while away is not possible via desktop; the complement is a second deliver target such as Telegram (`deliver='origin,telegram'`).

## Delivery Platform Constraints

- **WebUI** — not a supported delivery target for cron output. `deliver: 'origin'` in WebUI fails with `unknown platform 'webui'`. Always use `deliver: 'local'` for jobs created from or running under WebUI.
- **Matrix** — can be unstable; timeouts cause "Matrix send failed" delivery errors even when the script itself ran fine.
- **Buzz (Nostr-based)** — reachable as an origin platform when the job was created from a Buzz chat; prompt body should reference "the user" or "the orchestrator channel" rather than the platform name. Not targetable via `deliver:` key by name — use `origin`.
- **Telegram/Discord/Signal** — supported; `deliver: 'origin'` works for these.

The cron config `mirror_delivery: false` means output is only sent to the origin platform. With `mirror_delivery: true`, it would fan out to all connected platforms.

## Backup Git Script Pattern

The typical no_agent backup script pattern (used by both the Obsidian vault and AI-Wiki backup jobs):

```bash
#!/usr/bin/env bash
set -euo pipefail

REPO="/path/to/repo"
cd "$REPO"
git add -A
if git diff --cached --quiet; then
    echo "No changes to commit."
    exit 0
fi
git commit -m "Backup: $(date '+%Y-%m-%d %H:%M')"
git push origin main
echo "Backed up successfully."
```

Key points:
- `set -euo pipefail` — fail fast on any error
- Check for staged changes before committing (avoids empty-commit errors)
- `exit 0` when nothing to do keeps the cron output clean ("silent = no changes" pattern)
- Remote must already be configured (`git remote -v`)

## Sub-minute cadence (double-fire pattern)

Cron expressions are minute-granularity — there is no 30-second or second-granularity
schedule. To get effective ~30s polling inside a 1-minute cron slot, use a no_agent
script that sleeps mid-run and re-checks:

```python
#!/usr/bin/env python3
"""Poll for work mid-sleep, double-fire inside one cron tick."""
import time, ...

def check():
    # ... your Gmail query or probe ...
    return results

new = check()
time.sleep(30)
new += check()       # second sweep 30s later
for item in new:
    print(...)       # output aggregates both sweeps
```

**How it works:** cron fires at `:00`, script checks immediately, sleeps 30s, checks
again at `:30`, prints any findings from either sweep, and exits before the next
minute tick. Max latency drops from 60s to ~30s, no agent turn needed for the
in-between check.

**Pitfalls:**
- The script must complete both sweeps within the cron minute (50s safe margin; do
  not use 58s sleep — account for API latency).
- Only use for read-only polling (monitoring scans, health checks). Never for
  state-changing work where a crash after the first check but before the second
  produces partial output.
- State dedup (if any) must handle both sweeps in one pass — the second sweep may
  rediscover items the first already found.
- The output log gets one entry per minute (aggregated), not per sweep.

## Agent-based cron: pre-run script design

Agent-based cron jobs (`no_agent=false`, `script:` set) fire in two
phases: the script runs first, then its stdout becomes the agent's
user message for that tick.

### Script stdout = agent context

The entire stdout of the script is the only information the agent
receives about *this tick*. It has no conversation history, no chat
transcript, no memory. The script must produce all the context the
agent needs to act.

**Silent-agent diagnosis:** a 0-byte output file with `last_status: ok`
means the script printed nothing. The agent received an empty user
message and replied "OK." Before debugging the agent logic, check the
script's standalone output — if the script prints nothing, the agent
has nothing to do.

### State-file dedup for change-detection pre-run scripts

When a pre-run script's job is to detect change (new YouTube video,
new inbox items) but does not use the monitor gate, the script must
implement its own dedup or it prints the same result every tick and
the agent re-reports duplicate findings.

Pattern — store the last-seen value in a state file, print nothing
when unchanged:

```bash
STATE=~/.hermes/scripts/state/<job-name>-last-id
ID=$(...fetch the current value...)
[ -z "$ID" ] && exit 0
[ -f "$STATE" ] && [ "$(cat "$STATE")" = "$ID" ] && exit 0
mkdir -p "$(dirname "$STATE")"
echo "$ID" > "$STATE.tmp" && mv "$STATE.tmp" "$STATE"
echo "$ID"
```

Rules:
- The state dir (`~/.hermes/scripts/state/`) is persistent across cron
  ticks — no cleanup needed.
- When the value changes, the script prints it once; subsequent ticks
  stay silent until the next change.
- **The prompt must handle empty output.** Include 'If the script
  output is empty, reply with exactly [SILENT]' at the top, or the
  agent will reply "OK" and produce a delivery when nothing happened.
- **Seed the state file on first install** so the first tick after
  deployment doesn't re-report an already-known item.
- This is simpler than the monitor-gate pattern (no cron config
  change needed) but relies on the agent being told to go silent on
  empty input.

### Re-print pending items every tick

When using a pending-queue + processed-set design:

- The detection script checks `processed` and skips already-seen items.
- If items sit in `pending` that are ALSO in `processed` (e.g. after a
  state restore or manual queue re-insertion), they will never be
  printed and the agent will get an empty turn.
- **Fix:** the script must also check the `pending` queue and re-print
  any items still waiting — not only newly detected ones. Or separate
  the timing: don't mark an item as `processed` until the agent confirms
  the work was actually done.
- **Alternative:** skip the two-phase split entirely; let the agent do
  detection + write in one turn and use the pre-run script only as a
  notification gate ("N items found, run your detection prompt").

## Monitor-gated Watchdog Cron Jobs

Use this pattern for silent health checks that only cost LLM tokens when something breaks. The `monitor` field runs a deterministic source each tick, hashes its output, and **skips the agent entirely** when the output is identical to the previous tick.

### When to use

- Service health watchdogs (Honcho, gateway, Docker stacks)
- Resource threshold monitors (disk near-full for the first time)
- Any check where silence is the expected healthy state and agent turns are wasted on "everything is fine"

### Script constraints

The monitor source must produce **byte-identical output** on consecutive healthy ticks, or every tick will look "changed" and wake the agent. That means:

- **No timestamps, no dates, no wall-clock values.** The check time is recorded in the cron output log, not the script output.
- **No version strings from dynamic sources** (package version queries) unless the version is expected to remain stable. A `pip upgrade` that changes the version string triggers one false wake — tolerable if infrequent.
- **No random ordering** (sorted output, deterministic iteration).
- **Exit code does not matter for the monitor** — only stdout is hashed. A script that exits non-zero but prints nothing triggers no change (identical empty output each tick). If you need to alert on non-zero exit, use a no_agent design or print different text on failure.

### Script design pattern (health-check example)

```python
#!/usr/bin/env python3
"""Health check for a service. Deterministic output."""
# ... run checks, collect failure messages ...
failures = []
if failures:
    print("FAIL service-name")
    for f in failures:
        print(f"  - {f}")
else:
    print("OK service-name")   # identical every healthy tick
```

### Cron job creation

When creating, use the `monitor` parameter (not `script`):

```python
cronjob(action='create',
    name='my-service-watchdog',
    schedule='0 7,19 * * *',
    monitor='health_check.py',     # runs each tick, gates the agent
    prompt=(
        'You were woken because the health-check monitor output CHANGED.\n'
        '1. Run the check script: python3 .../health_check.py\n'
        '2. Diagnose the failure from its output.\n'
        '3. If fixable (e.g. known missing package), apply the fix.\n'
        '4. Re-run the check to confirm it now prints OK.\n'
        '5. Report concisely: what broke, what you did, current status.'
    ),
    enabled_toolsets=['terminal'],  # only what the watchdog needs
    deliver='origin',
)
```

The monitor path resolves relative to `~/.hermes/profiles/<profile>/scripts/`, same as `script`.

### First tick behavior

The first tick always runs as a baseline — the agent wakes once to establish the healthy output, then goes silent. Set up the job during a known-healthy period so the baseline is the OK output.

### Watchdog prompt design principles

- **Self-contained** — the prompt is the agent's only context on a waking tick. Include exact paths, diagnosis steps, known fixes, and re-verification instructions.
- **Tool-restricted** — set `enabled_toolsets` to only what the watchdog needs. A health watchdog that only runs checks and `pip install` needs `['terminal']`, not a full complement.
- **Re-verify before reporting** — the agent should run the check script again after any action and confirm the OK line appears. Report what it did and whether the check now passes.
- **Do not restart services unless explicitly authorized** — the watchdog scope is diagnosis and lightweight auto-fix (pip install). Reboots, restarts, and config changes require user approval.

### "Gateway not running" false positive

When creating a cron job, the tool may report `gateway_running: false` with a warning that the job won't fire. This is a false positive on platforms where `ps` is unavailable (minimal containers, restricted shells). Verify scheduler liveness directly:

```bash
ls -la --time-style=full-iso \
  ~/.hermes/profiles/<profile>/cron/ticker_heartbeat \
  ~/.hermes/profiles/<profile>/cron/ticker_last_success
```

If the heartbeat timestamp is within the last few minutes, the scheduler is alive and the job will fire on schedule even though the process check failed.

### Related patterns

- `references/disk-watchdog-monitoring.md` — no_agent watchdog (always runs, fixed output). Monitor-gated is the agent-based complement: silent at rest, intelligent on failure.

## Destructive Pattern Pitfall in Prompts

The `cronjob_manage(create)` tool blocks prompts containing `rm -rf`, `rm --recursive`, or similar destructive filesystem patterns (threat pattern `destructive_root_rm`). Even a targeted `rm -rf /tmp/my-job-dir` is caught. Do not bypass the guard by obfuscating the command — the engine scans for the pattern, not your intent.

**Workaround:** use timestamped or UUID-rotating unique directories instead of recycling a fixed path. Never delete the old one; the cron engine manages its own temp cleanup.

```bash
AUDIT_DIR=/tmp/job-audit-$(date +%Y%m%d-%H%M%S)
# Then clone into that unique dir. No rm -rf needed.
```

The first-run audit or scout job that cleans and re-pulls each time is the most common trigger. Always rewrite to a unique path per run.

## Creating Recurring Audit / Scout Jobs

For cron jobs that clone a repo, scan for findings, and open PRs or issues:

1. **Self-contained prompt** — the job runs in a fresh session with no chat history. Include: exact gh auth state, repo URLs, base branch name, build/test commands. Also **explicitly tell the agent which tools to use for web access** — the cron environment may not have all the tools the interactive session has. If the agent needs external data, specify `web_search` as the primary tool rather than relying on `web_extract`, `curl`, or `execute_code` (which may be blocked or misconfigured in cron sessions). If a tool is unavailable despite the prompt authorizing it, verify the cron platform's toolset in `config.yaml`'s `platform_toolsets` — the `cron:` entry may need adding or extending.
2. **Set `continuity: True`** — each run sees its own previous output, enabling dedup (don't re-raise findings already reported in the last run). Without it, every run starts blind.
3. **Sync fork before clone** — `gh api repos/<owner>/<repo>/merge-upstream -f branch=<branch>` before cloning. Tolerate 409 (conflict — upstream unmergeable, continue).
4. **Clone fresh per run into a unique timestamped directory** — avoids the `destructive_root_rm` threat-pattern block (see above).
5. **One action per run** — cap at 1 PR or 1 issue per run by design, not by chance. The prompt should enforce it.
6. **Verify gate before commit** — build + test commands in the prompt (`npm ci && tsc -b && vite build && vitest run`). If any fail, fall back to filing an issue with the proposed patch.
7. **Hard wall-clock cap** — include in the prompt: "you have a 2-hour budget; stop at 2h and report partial."

## Creating One-Shot In-Chat Reminders

Use this pattern when the user wants a reminder delivered to the conversation rather than a calendar event or a message to a third party:

1. Read the active conversation routing values (`HERMES_SESSION_PLATFORM` and `HERMES_SESSION_CHAT_ID`) and use an explicit delivery target, e.g. `--deliver 'matrix:<room-id>'`. Do not rely on `origin` when the job is created from a shell or delegated context.
2. Create an ISO-timestamp job with `--repeat 1` and a self-contained prompt. With the CLI, put both positional arguments (`schedule`, then `prompt`) **before** option flags:
   ```bash
   hermes cron create '2026-08-03T18:00:00-05:00' \
     'Deliver exactly this reminder to Liam: Text Justin about stuff. Do not message Justin or change calendar events.' \
     --name 'Text Justin reminder' --repeat 1 \
     --deliver 'matrix:!room:example.org'
   ```
3. Verify the persisted job, not just the creation response: confirm `schedule.kind: once`, `repeat.times: 1`, `repeat.completed: 0`, the explicit `deliver` target, and the job's `origin` metadata in the job listing or `cron/jobs.json`.
4. Verify timezone conversion against the supplied IANA timezone. Do not silently accept a contradictory UTC assertion: in daylight time, `18:00 America/Chicago` is UTC−05:00 (23:00Z the same day); 00:00Z is 19:00 CDT. State the conflict and prioritize the explicitly requested local civil time unless the user corrects it.
5. Confirm the scheduler gateway/ticker is running. Do not manually run a future reminder as a test because that would deliver it early.

### Prefer `--no-agent --script` for exact-text one-shot reminders

For a reminder whose text must be delivered *verbatim* (no rephrasing, no lookups), use the `--no-agent` script variant instead of an agent-based job. It prints the exact string and the scheduler delivers stdout directly — no LLM in the loop.

```bash
# 1. Script under ~/.hermes/scripts/ that prints the exact message
cat > ~/.hermes/scripts/my-reminder.py <<'EOF'
print("Text Justin about stuff - see My Tasks for details.")
EOF
chmod +x ~/.hermes/scripts/my-reminder.py

# 2. One-shot job, explicit Matrix room target, repeat 1
hermes cron create '2026-08-15T09:00:00' \
  'Reminder text' \
  --name 'My one-shot reminder' \
  --deliver 'matrix:!room:example.org' \
  --script 'my-reminder.py' --no-agent --repeat 1
```

Points:
- **`--repeat 1` + ISO timestamp** = one-shot (persisted as `once`, `repeat.times: 1`).
- **`--no-agent` atomic reminders avoid the "inference config drifted… job unpinned" failure**: agent-based (prompt) jobs get *skipped* when the globally configured model/provider changes after creation (e.g. `deepseek-v4-flash` → `deepseek-v4-flash-0731` or → `gpt-5.6-terra`). Script-only jobs never call inference, so they always fire. **Rule: for deterministic reminders/alerts, prefer `--no-agent --script` over agent-based jobs.**
- **Verify by running the script standalone** (a fresh `python3`/bash via `execute_code`, not the terminal lifecycle-guard path) and confirm stdout byte-for-byte equals the intended message; then confirm the persisted job's `deliver` target and `repeat.times: 1` in `hermes cron list`, and that the gateway ticker is running.
- If `terminal` crashes with `embedded null byte` while scanning a referenced script (a lifecycle-guard quirk), run the script for verification through `execute_code` (subprocess) instead of the shell wrapper.

## Engine-level Dispatch Failure: "exited before ownership acknowledgement"

**Signal:** Multiple jobs fail with identical `Restart-safe cron worker dispatch failed: cron external worker exited before ownership acknowledgement (exit 1); worker stderr: Traceback ... ModuleNotFoundError: No module named 'ruamel'`. Individual jobs are fine — the cron engine's external worker is dying at its own startup import, before it touches any job.

**Root cause:** The worker is spawned as the gateway's `sys.executable -m cron.scheduler` (see `cron/scheduler_worker_env.py`), inheriting the gateway's Python interpreter. Its bootstrap (`pin_hermes_tree_on_pythonpath`) is supposed to restore the committed-dependency site-packages onto PYTHONPATH — but that only happens when a PM committed-venv record exists (`pm.environments.committed_venv(project_root)` returns a path). Without it, only the repo tree is pinned; the interpreter lacks `ruamel.yaml` and dies at the first third-party import.

The source docstring calls this issue #122222: *"the child dies at its first dependency import (`No module named 'ruamel'`)"*.

**Diagnostic steps (read-only):**

1. **Confirm engine-level failure, not job-specific.** Find multiple jobs in `jobs.json` with identical `Restart-safe cron worker dispatch failed` errors. If only one job errors, the pattern is different.
2. **Verify the import chain that fails.** The error traceback shows `cron/__init__.py` → `cron.env_settings` → ... → `from ruamel.yaml import YAML`. The root is always `ruamel.yaml` for the engine; other dependencies (e.g. `yaml`, `PyYAML`, `requests`) follow the same pattern.
3. **Check whether the repo's in-tree venv has the dependency.**
   ```bash
   /home/liam/.hermes/hermes-agent/venv/bin/python -c "import ruamel.yaml"
   ```
   If this succeeds, the gateway is NOT running under the repo venv — the worker inherits a different interpreter.
4. **Test whether PM's committed-venv record exists.**
   ```python
   import sys; sys.path.insert(0, '/home/liam/.hermes/hermes-agent')
   from pm.environments import committed_venv
   from pathlib import Path
   print(committed_venv(Path('/home/liam/.hermes/hermes-agent')))
   ```
   `None` = no committed generation → worker gets only the repo tree pinned, dependencies missing.
5. **Identify the gateway's actual interpreter** (on its host):
   ```bash
   readlink /proc/$(pgrep -f 'hermes_cli' | head -1)/exe
   ```

**Fix options (state change — approval required before writing/restarting):**

- **Root fix:** Run the gateway under the repo venv that already has the dependencies. On the gateway host, restart via the venv python path.
- **Alternative:** Repair PM's committed generation so the worker bootstrap can restore site-packages itself: `hermes pm repair`.
- **Symptom fix (works but leaves PM uncommitted):** `pip install ruamel.yaml` into whatever interpreter the gateway is actually running on.

**Two-container gotcha:** In a two-container setup (hermes-agent + hermes-webui), the gateway runs in the agent container. Jobs.json and output logs are visible from WebUI via shared volume, but the gateway process (`ps`, `/proc`, `hermes pm`, `pip`) lives in the other container. Do NOT conclude the gateway is dead or unreachable because you can't see it from WebUI — access the agent container's shell instead.

## Verification Checklist

- [ ] `cronjob(action='list')` — inspect all jobs
- [ ] Read the most recent output log for failing jobs
- [ ] Confirm script exists at the correct profile-specific path (for no_agent jobs)
- [ ] Confirm `deliver` setting matches the platform (local for no_agent/WebUI)
- [ ] Run `cronjob(action='run')` to test
- [ ] Read the new output log to verify content
- [ ] Check `last_status` and `last_delivery_error` cleared

## References

- `references/no-agent-delivery-errors.md` — Common no_agent delivery error patterns and fixes
- `references/backup-git-scripts.md` — The two backup git scripts (Obsidian vault, AI-Wiki) and their setup
- `references/disk-watchdog-monitoring.md` — no_agent disk usage watchdog script template, threshold testing, and cron registration workflow

## Related Skills

- `system-diagnostics` — Hermes system-wide diagnostics (config, toolsets, gateway)