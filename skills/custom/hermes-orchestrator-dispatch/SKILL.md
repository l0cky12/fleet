---
name: hermes-orchestrator-dispatch
description: "Route orchestrator work to installed specialist profiles."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [orchestrator, delegation, routing, profiles, dispatch]
---

# Hermes Orchestrator Dispatch

## Purpose

Use when an orchestrator profile must route a task to specialist Hermes profiles
(or spawn subagents) and monitor the result. Covers: discovering which specialists
actually exist, choosing the right one, writing a self-contained delegation
contract, sequencing dependent work, and monitoring without burning context.
For the specialist **response contract** and delivery discipline, use
`specialist-response-delivery`; for gathering box state, use `system-diagnostics`.
For verifying or recovering a deliverable a worker claims to have written — including
why a read-only specialist cannot land a named-path file, and how to retrieve a garbled
or missing text deliverable from the kanban store — see
`references/file-deliverable-recovery.md`.

To run a specialist profile's persona inside a subagent when that profile cannot take a card — and
to reconcile its advisory output against ground truth before delivering it — see
`references/specialist-persona-subagent.md`.

## 0. Interpret garbled input before routing

When the user's input contains severe phonetic/spelling garbling (multiple transposed
or corrupted letters per word, word-boundary errors like "micreosoft server" ambiguously
mapping to either Microsoft or Minecraft server) that could produce distinctly different
domains — different research target, different tooling, different specialist profile —
clarify the intended meaning before dispatching. A wrong guess costs a full delegation
round-trip (cancel task + recreate + re-dispatch) that one clarifying question would
have avoided.

The SOUL.md's "ask only when ambiguity would change the plan" rule licenses this:
ambiguity DOES change the plan when the research target, tooling stack, and required
specialist profile are all different. A single short `clarify` call ("Do you mean X or
Y?") is cheaper than a cancelled task.

## 1. Discover real capabilities — do NOT trust the registry

The orchestrator system prompt ships a static profile registry (backend-developer,
devops-engineer, code-reviewer, etc.). **Those names often do not exist on the real
box.** Before routing, ground every specialist in reality:

1. `hermes profile list` — gets the installed profile names.
2. For each candidate, read its persona: `<home>/.hermes/profiles/<name>/SOUL.md` —
   the `## Role` block states the true domain. (config.yaml alone rarely shows the role.)
3. A dispatcher silently drops a card with an unknown assignee; only route to a name
   that `hermes profile list` reports.

See `references/current-specialist-roster.md` for an as-of snapshot of the roster
and each profile's one-line role.

**Keep the roster reference current.** When a new specialist profile is created,
update this reference AND the orchestrator's SOUL.md (§6 specialist roster + §7
overlapping-domains table). A profile not registered in either routing surface is
unreachable from orchestration.

## 2. Routing order

Capability match → narrowest profile → risk alignment (profile risk ≥ task risk) →
tool availability → cost efficiency → availability. Never force-fit; if no installed
profile matches, say so rather than doing the specialist's work yourself.

**Trivial-scope bypass:** when the deliverable is a plan covering ≤3 services,
a well-understood topology, and established infrastructure context (Proxmox LXC/
Docker on homelab, known IPs), produce it directly. Dispatch to prometheus only
when the plan warrants it: novel topology, new provider/infrastructure,
multi-team dependency, sensitive security architecture, or explicit user request
for a specialist planner. The SOUL.md's delegation-mandate already names this
exception ("trivial one-shot planning MAY stay direct"); this rule makes it
actionable.

### 2a. Provider-bias recusal — see `references/provider-bias-recusal.md`

When the user asks to compare AI providers and your own model's provider is in
the set, recuse yourself and delegate to a neutral researcher. Full rules and
contract pattern in the reference file.

## 3. One owner per task; pick the allocation shape consciously

- **One owner per task** — give the whole task to one specialist, not shared ownership.
- **Small greenfield app** (a compact CRUD service): assign ONE primary implementer
  to own backend + templates + static assets together. Splitting backend vs frontend
  across parallel agents on the *same directory* forces handoff races on shared files.
- **Large / multi-domain build**: route as a **sequential dependency chain** —
  implementer → dockerizer → reviewer → docs — not parallel-on-shared-files. Each
  later stage consumes the earlier stage's committed output.

### 3a. Never fan out dependent subagent tasks in one dispatch

`delegate_task` accepts a list of tasks and runs them **in parallel** — it does not sequence
them for you. If task N needs task 0's on-disk output (verify-after-implement, report-after-
verify), do NOT put them in one batch: the verifier races the implementer on the same
directory and both produce false failures and write conflicts. The fix when it happens:
`action='stop'` the dependent children immediately (they still return partial results —
ignore those), let the sole implementer finish, and run the dependent stages yourself or
re-dispatch them after. Prevention: if the goals in your `tasks` array reference each
other's output or share a directory over time, collapse them into ONE task whose contract
says "implement, then run the gates, then report" — the implementer's own contract is the
cheapest place to bundle verification.

### 3b. No implementation specialist installed? Drive the coding CLIs via subagents

The roster may contain only orchestration/operational profiles (no backend-developer,
code-reviewer, etc. — check `hermes profile list` / the roster reference). Do NOT
fabricate a specialist or write the app yourself. The working fallback is to route the
build through the **coding-agent CLIs** (`claude` / `codex`), each driven by one leaf
subagent, with a concise flow:

1. **Write an authoritative spec file into the repo first** (`BACKEND_SPEC.md`,
   `FRONTEND_SPEC.md`) — requirements, models, endpoints, numerics rules, env vars,
   and an explicit verification gate. The subagent's job is "implement this file."
2. **Dispatch one subagent per stage** (backend → frontend → docker), as a parentless
   leaf that runs `claude -p '...' --allowedTools 'Read,Write,Edit,Bash' --max-turns 60`
   (or `codex exec`) for real generation, plus direct `npm`/`pytest` runs to verify.
3. **Gate-driven acceptance** — the spec must name a command whose real pass output
   ("`N passed`", "`dist/index.html` emitted") is required before accepting. Fix by
   editing the code via the CLI subagent, never accept-by-ignoring.
4. **Verify the gate yourself** after the subagent returns: re-run `pytest -q` /
   `npm run build` independently, and spot-read a spec-critical file (e.g. confirm the
   cut/bulk math and integer numerics). A subagent's "it's green" is a self-report, not
   proof — see §7 (Verify specialist claims independently).

Workstreams are strictly ordered when the frontend depends on the backend's API
contract and Docker wraps both — do not fan out stages that share a directory.

### 3c. Driving Codex for a PowerShell / script automation build (validated pattern)

When the deliverable is a standalone automation script (Google Workspace / Entra / infra
admin tool) rather than an app, and no specialist profile exists for the language, the
Codex-CLI-via-leaf-subagent path is the right shape. Real saves:

- **Preflight BEFORE dispatching** (all cheap, all avoid a wasted build):
  - Test framework present: check e.g. `Get-Module -ListAvailable Pester`; if absent,
    `Install-Module Pester -Scope CurrentUser -Force` first. Tests must run OFFLINE (no
    network/packages) so local iteration can't stall.
  - Implementer CLI reachable AND authed: `codex --version`, confirm `~/.codex/auth.json`,
    and `export CODEX_HOME=$HOME/.codex` is REQUIRED — the Hermes sandboxed HOME otherwise
    breaks Codex auth.
  - Push auth before planning a push: `git ls-remote origin` + `gh auth status`.
  - **Private-repo pre-existence gate — check BEFORE promising a push:** for a push to a
    fresh GitHub repo, run `git ls-remote git@github.com:<acct>/<repo>.git` first. If it
    returns `ERROR: Repository not found.`, the remote does NOT exist yet — STOP and
    tell the human to create the **empty private** repo on github.com (do NOT tick
    README/.gitignore/license, or the first push hits a non-fast-forward conflict).
    Never create the repo yourself via `gh repo create`, never `--public`. The local
    `git init -b main` + commit + `git remote add origin` can proceed regardless; only
    the `git push -u origin main` is deferred until the repo exists.
- **Dirty-tree isolation:** when `main` carries pre-existing unrelated uncommitted changes,
  create the topic branch FIRST (uncommitted changes ride onto it), implement only inside the
  new folder, and at commit time stage ONLY that folder — never `git add -A` / `git commit -a`.
- **Codex invocation:** add `--skip-git-repo-check` when the worktree is dirty and
  `--sandbox danger-full-access` for a local repo-confined build that must shell out to
  pwsh / restore packages. **There is NO `--max-turns` flag in Codex 0.146.x** — if you see
  `error: unexpected argument '--max-turns' found`, it was rejected. Bound turns via a
  config override instead: `-c model_max_turns=80`. If Codex stops before finishing, resume
  the session with `codex exec resume --last`. Fall back to `--full-auto`, then
  `--dangerously-bypass-approvals-and-sandbox` (acceptable ONLY for a local, repo-confined
  build), only if the sandbox blocks the required writes/shell.
- **Spec → Codex → self-run gate:** write the authoritative spec to a NON-committed path
  (e.g. `/tmp/*_SPEC.md`), have the subagent implement it verbatim with Codex and return the
  REAL captured test output, then re-run the gate YOURSELF. Iterate only the new folder.
- Never let a leaf subagent hand-author a substitute when Codex fails; report BLOCKED.
  Exact, version-accurate CLI recipes — Codex `exec` flags, `claude -p --model claude-opus-4-8`
  as an independent reviewer, the Pester `[ref]$err` parse-check footgun, and the
  git-landing/merge discipline — are in `references/coding-agent-cli-invocations.md`.
- PowerShell/script-automation gotchas — Windows `pwsh` vs `powershell` 5.1 runtime check
  (`.NET` method errors like `IsPathFullyQualified`), Excel-exported CSV comma pollution,
  429 rate-limit retry/backoff, Snipe-IT soft-delete API shape, live-token redaction, the
  env-var-driven credentials/URL param pattern, and the user-preferred **Codex-build →
  Claude-CLI independent review** gate before landing — are in
  `references/powershell-script-automation-build-notes.md`.

## 3d. Desktop / dotfiles config change with OFFLINE dry-run validation (validated pattern)

When the deliverable is a **desktop-environment config change run only on the live target
outside the agent container** (e.g. rewriting a Hyprland/waybar/alacritty auto-configure
script, a `monitors.conf` generator, any config whose real effect needs a running
compositor the headless env lacks), the workflow that works:

- **Demand a `--dry-run` mode in the contract.** Because the live target isn't reachable,
  the implementer must add a simulation path the offline container CAN run: read inputs from
  `$SIMULATED_*` env vars or stdin, AND a flag that prints what WOULD be generated (config
  content + assignment mapping) **without** calling the live IPC client or writing files.
  This is the difference between "I think the logic is right" and provably exercised logic.
  Example: the monitor auto-switch script took `--dry-run`, `SIMULATED_MONITORS="eDP-1 DP-9"`,
  and printed the exact `monitors.conf` + per-workspace targets + focus monitor.
- **Keep `set -euo pipefail`, bash 4+** and the existing idempotency (state-file short-circuit,
  `--force` reload/notify) — preserve the script's original conventions.
- **Test multiple branches yourself after it returns:** laptop+external, external-only
  (lid closed → no built-in panel line), multiple externals (first-wins), laptop-only revert.
  Re-run `bash -n` and the `--dry-run` scenarios directly — don't accept the subagent's
  printed transcripts as proof. A headless subagent will claim "logic verified"; only your
  own re-run is evidence.
- **Do-not list is critical:** forbid commit/push/stow/restart/apply-the-rule. The agent edits
  only the Stow SOURCE paths in the repo, never the live `~/.config` symlinks. Write the
  results back under the repo path (e.g. `hypr/.config/hypr/...`).
- **Respect the user's "leave dormant files in place" choice**: don't delete dead profiles/
  `.lua`/`.bak` unless asked — a small conservative diff survives review better than a
  wholesale removal.
- Reporting: a `--dry-run`-verified build is `complete` for the *logic*; the live
  reload/move/focus path stays `unresolved_items` until tested on real hardware.

## 3e. GUI-toolkit app (GTK4/PyGObject) authored & validated in a headless container (validated pattern)

When the deliverable is a **desktop GUI app** (GTK4 + Python/PyGObject, Qt, etc.) whose real
target is the user's graphical desktop (e.g. Arch + Hyprland/Wayland) but the authoring box
is a headless container with **no GTK, no display server, no brightnessctl/backlight**, you
CANNOT launch the GUI there. Do not claim it runs. The honest, provable validation split:

- **Syntax gate that needs no GUI:** `python3 -m py_compile <each .py file>` — compiles every
  module without importing GTK. This is the reliable "no syntax errors" proof.
- **Static wiring walkthrough, not live clicks:** you can't *exercise* signals without a
  running window, but you CAN grep the source and verify each control's handler is connected
  against the contract's expected signal names — slider→`"value-changed"`, `Gtk.Switch`→
  `"notify::active"`, `Gtk.ComboBoxText`→`"changed"`, buttons→`"clicked"`, sidebar `Gtk.ListBox`
  `"row-selected"`→stack switch, CSS load→`Gtk.CssProvider`. Report it as "wiring confirmed
  by source inspection; runtime behavior must be verified on the real desktop."
- **Import guarding is part of the spec, not optional:** instruct the implementer to wrap
  `import gi`/Gtk in try/except and print a clear message ("Install python-gobject and gtk4")
  so a missing local dep fails readably instead of a raw traceback.
- **Hybrid real-or-preview control is a common, reusable motif:** detect capability at import
  (e.g. `shutil.which("brightnessctl")` AND a `/sys/class/backlight/*` device) → `mode="live"`
  drives real hardware; otherwise `mode="preview"` no-ops and the UI footer shows which mode.
  Verify the `mode` attribute exists and the footer reads it even when the box reports
  `"preview"` (which it will here — no brightnessctl).
- **Require the honest-limitation report:** after the subagent returns, re-run `py_compile`
  yourself and spot-check the signal wiring grep — never accept the subagent's "it's green".
  State plainly in the final answer: syntax OK + static wiring confirmed, GUI not launched
  here, deps missing on this box.
- Mocked display/resolution changes must update UI label text only and NEVER call
  xrandr/wlr-randr — put that in the DO-NOT list.
- Exact GTK4 API conventions that passed validation (signal names, CSS provider wiring,
  import guard) are in `references/gtk4-pygobject-build-notes.md`.

## 3f. Coding-agent CLI footguns from a two-playbook build

Validated on a PaperCut NG Ansible build where the `devops-engineer` profile was absent and
the user's own keystore-property spec turned out wrong. Repetition-worthy:

- **Claude Code `-p` returns bare `Execution error` on long prompts.** Short single-topic
  prompts succeed consistently; a multi-point (>~400 char) prompt errors with no detail.
  Split large requests into several short, one-topic `-p` calls. The CLI also chokes with
  `Execution error` on some edit prompts — retry, or break into smaller edits; then verify
  the file landed via git/stat because the CLI may not confirm (here the edit DID land
  despite the report saying syntax-check was skipped).
- **`kill`ing a backgrounded subagent doesn't stop its work.** A dispatch terminated for a
  weak contract kept running ~9 min, wrote conflicting files into the same folder, and its
  async batch result arrived later anyway. After ANY kill/re-dispatch on the same directory:
  `ps aux | grep` for the CLI, check file mtimes, and re-verify on-disk state yourself. Do
  not trust an earlier read once a writer may have touched the path.
- **A dead-in-the-water dispatch can still contribute a correct factual claim.** The same
  terminated anvil dispatch researched official docs and correctly contradicted the user's
  spec (NG property names). Weigh subagent output by content + citations, not liveness.

## 3g. Verify user-provided facts when a specialist contradicts them

User "authoritative spec" facts can be wrong for the exact in-use version (here:
`server.keystore.*` for PaperCut NG 25; true namespace is `server.ssl.*`). When a
subagent/researcher surfaces a contradiction, don't silently ship either side: route a
read-only `deep-researcher` verification against current official docs, give the verdict to
the user (they know their environment), then apply the corrected value and re-run the gates.
See `references/papercut-ng-keystore-namespace.md` for the confirmed NG 25 facts.

## 3h. Remote read-only discovery must be executable as pasted

For remote infrastructure discovery, especially over SSH, provide a complete copy/paste block that initializes every variable it uses before referencing it. Do not split `PC_SERVER_DIR=...` into a separate optional step: users commonly paste commands selectively, and an unset variable can silently become `/server.properties` or cause `find` to search an empty path. Prefer absolute, already-discovered paths when the user has supplied them, and show the initialization immediately before dependent commands. Keep discovery commands read-only, scope output to selected properties, and redact values containing passwords, secrets, tokens, private keys, or key material. When the user returns command output, preserve confirmed facts (for example install root, service unit, and listening ports) and ask only for the remaining unknowns.

## 3i. Separate local evidence from unavailable target systems
Before dispatching infrastructure research, explicitly classify access boundaries. Local Hermes files, session history, and an Obsidian vault may be readable even when the target server, production network, certificate authority, or account is not. Tell the specialist exactly which sources are available and which are unavailable. Require the result to distinguish documentation validation from runtime validation, and never let a specialist claim host state, certificate issuance, service health, or successful deployment without direct evidence from the target.

When a user supplies a detailed research scope, do not repeatedly ask for facts that can be discovered locally or are already explicit. Ask only decisions that materially change architecture, routing, evidence standards, or output. Obtain one final shared-understanding confirmation before dispatching, then dispatch the narrowest real installed profiles.

## 3j. Evidence-backed deep-research fan-out (validated pattern)

For a large research brief (multiple primary questions, citation/evidence-labeling
requirements, framework comparisons), split into 2-3 parallel leaf subagents by
question, not by source. Contract essentials that worked (see
`references/deep-research-fanout-dispatch.md` for the full pattern and failure log):

- **State the output contract in the contract, not the goal.** Put "your FINAL
  message must BE the complete markdown deliverable" inside each task's context;
  the goal line is not enough.
- **Require evidence labels per claim** (Verified fact / Analysis / Conflict /
  Unknown), commit-specific GitHub permalinks (blob SHA via
  `api.github.com/repos/<o>/<r>/commits?path=<p>&per_page=1`), full-file fetches
  from raw.githubusercontent.com (never snippets), and "report searches attempted
  + example counts."
- **Cap the inspect-then-write sequence for weak models.** One task failed to emit
  its deliverable three times (final message was literally `#`/`##`) despite an
  explicit final-message requirement. Partial fix: "after at most N file reads,
  STOP reading and WRITE the section as your final message." When it still fails
  after ~3 attempts, STOP re-dispatching (three-attempt ceiling) and fall back:
  read the subagent's transcript for verified evidence (fetch commands, SHAs,
  fetched file contents) and inspect the key source files yourself, labeling the
  assembled section as orchestrator-assembled in the final report.
- A crashed delegation batch (owner exited, outcome unknown) is transient —
  re-dispatch the same contract unchanged; check the task logs first to confirm
  the children died mid-run rather than finished.
- A single delegate_task subagent that disappears mid-flight (no completion signal delivered, transcript shows a pending/paused tool call) requires a takeover, not a retry. The subagent's in-flight state (compose files, containers, installed packages) is live on the filesystem — re-dispatching would duplicate work and race the same resources. Read the tail of the live transcript at `~/.hermes/profiles/<profile>/cache/delegation/live/<id>/task-0.log` to find the last completed action. Continue from that point yourself, carrying forward any on-disk state the lost subagent created. Do not re-dispatch the contract.

### 3k. Iteration-cap recovery for complex multi-step builds

When a subagent building a multi-component project (Docker app with multiple
data-source pollers, mock upstreams, templates) hits the iteration cap during
verification, it may return useful partial work: fixed bugs, passing unit tests,
an OK-state container snapshot, a documented unfixed bug, and a clear statement
of what remains.

**Recovery protocol:**

1. **Read the full summary, not just the head/tail.** The subagent's result is
   saved to disk as a complete file (`subagent-summary-*`). It was truncated in
   your context but is complete on disk. Read it at `offset=1` — the full text
   is the authoritative record of surviving findings.
2. **Extract surviving findings, not the full transcript.** The live transcript
   (task-N.log) is a wall of tool I/O you already dispatched. Don't re-read it.
   The summary file + your memory of what you dispatched is enough.
3. **Dispatch a tight follow-up contract for the exact delta.** List only the
   unfinished items (e.g. "fix this one-line bug in failed_section(), rebuild,
   capture degraded-state curl output"). Carry accepted findings forward
   explicitly in the follow-up's context. Scope it to 15-25 tool calls — if
   the remaining work is still large, split further.
4. **Do NOT re-verify accepted work.** The prior subagent's verified OK-state
   container output is accepted evidence. Don't send the follow-up to re-run
   already-passing tests or recapture OK-state screenshots. Focus entirely on
   the remaining delta.
5. **Pick a model proportionate to the follow-up.** The follow-up is smaller
   and more operationally focused (fix-rebuild-curl-kill-cleanup). A lighter
   execution model is often sufficient and cheaper than the heavy-reasoning
   model used for the initial build.

This is distinct from §3j's crash-recovery (re-dispatch the same contract
unchanged for a transient mid-run crash). Here the subagent ran to completion
but hit the iteration budget mid-verification — the follow-up needs a narrower
contract and accepted-findings carry-forward, not a re-run from scratch.

### 3l. Late-arriving async delegation results: cross-check protocol

**Recovering truncated deliverable text from JSON-on-disk batch results.**

When the delegation batch delivery notification truncates the body (head+tail
window), the stored summary file on disk is almost always complete — the
truncation is the notification's delivery budget, not a lost write.

If the summary file is a single-line JSON blob (check with `wc -l`), `read_file`
will also truncate it because the one line exceeds the char budget. Do NOT
re-read it at different offsets looking for the missing segment. Instead:

```
python3 -c "import json; d=json.load(open('<path-to-summary-file>')); print(d.get('report_markdown','') or d.get('deliverables',''))"
```

This extracts the deliverable field from the complete JSON on disk regardless
of line count. Pipe through `wc -c` first to confirm you aren't flooding your
own context, or write to a temp file and read back paginated.

When the deliverable field is itself large (20K+), extract only the portion
between two known markers to re-surface the truncated segment:
```
python3 -c "
import json
d=json.load(open('<path>'))
r=d.get('report_markdown','')
i_start=r.index('## 7. Already')   # section that disappeared in truncation
print(r[i_start-100:i_start+800])
"
```

This recovers the exact missing segment without re-reading the whole deliverable.

When using `delegate_task` for research fan-outs, `[ASYNC DELEGATION BATCH COMPLETE]`
notifications can and do arrive after you have already synthesized and delivered your
answer — especially when subagents run long or the parent model is faster than its
children. This is expected, not an error.

**Cross-check protocol for late results:**

1. **Read the delivery notification** at minimum its head+tail (it may be truncated).
   If the body matters (feature lists, evidence, verification outcomes), read the
   full stored output from
   `~/.hermes/profiles/<profile>/cache/delegation/subagent-summary-*.txt` at offset=1.

2. **Compare against what you already delivered**, not against memory. Re-read the
   deliverable's relevant section if needed. Three outcomes:
   - **No new information** — results match what you already cited. Say "results
     confirm the report; no changes needed."
   - **Additional evidence** — supports but doesn't contradict. Note the strengthening
     but state why no revision is needed (e.g. "nucleus-shell has Polkit too → plain-claim
     label on gap #2 stands, ranking unchanged").
   - **Contradiction or missed finding** — if the late result surfaces something
     genuinely missed, issue a correction. Do not silently edit the already-delivered
     answer unless the conversation is still active on the same turn.

3. **Never re-deliver the same answer** just because a batch arrived late. If nothing
     materially changed, say so concisely and stop. A three-paragraph "no change" message
     is noise.

4. **Flag incomplete subagents in the delivery.** When a subagent's output was
   truncated (schema validation failure, hit max_iterations, or the `[SUMMARY TRUNCATED]`
   footer appeared), note what was recovered and what may be missing. The
   schema-validation failure affects only the return format, not the content — you
   can still use the stored full output. Record that the gap exists so the orchestrator
   doesn't later assume perfect coverage.

5. **One cross-check pass, not a loop.** Do not re-read every arriving batch against
   a moving deliverable. The deliverable is frozen once delivered. A late batch either
   confirms it, adds non-contradictory depth, or reveals a genuine gap you report
   as a follow-up. It never triggers a full re-synthesis.

### 3m. Pre-survey feature lists before batch build dispatch

When a user asks to bulk-build N distinct features into one repo (each with its own
branch/PR), do a **parent-side pre-survey of the feature list against the repo** BEFORE
fanning out build agents. Check each proposed feature for existing implementations and
drop/rewrite already-satisfied items. Cost: minutes of read-only greps. Cost of skipping:
each build agent re-runs research, and if a feature already exists the agent burns its
entire iteration budget discovering that fact and returns TRUNCATED with no deliverable
(observed 2026-09: 2 of 13 dotfiles features already existed; one agent produced zero
code). Also warn build agents explicitly — 'research fast, build early' — so discovery
is bounded, not open-ended. Clean up worktrees/branches an agent may have left behind
when truncation interrupts it mid-research.

### 3o. Research-capped → writer-from-cache pipeline (large research-to-document)

When a single subagent carrying both research + writing (a spec sheet, feature comparison, or multi-source report) hits max_iterations mid-research and never writes the deliverable, do NOT re-dispatch the full research-and-write contract. The cached pages are the valuable output — the iteration cap cut off the writing phase, not the research.

**Split into a two-phase pipeline:**

**Phase 1 — Bounded research agent.** Dispatch with explicit fetch caps and a time budget so it prioritizes breadth over depth:

```
Goal: Gather all authoritative sources on [topic]. 
Context includes: bounded fetch instruction — cap each web_extract, skip
pages that hang or 404, note blocked sources and move on, target ~X sources.
Return the cache paths and a structured summary of established findings.
```

**Phase 2 — Writer agent from cache.** After Phase 1 returns (even if capped), dispatch a writer-only agent that reads the cached sources and produces the final document. Key contract elements:

- Name the exact cache paths to read (`/tmp/fs_articles/`, `/tmp/fs_pages.json`, ledger at `$path`).
- List every established finding as `accepted` in the context so the writer doesn't re-research.
- Include the output schema (`deliverable_markdown`, `summary`) to force structured output.
- Explicitly forbid new web research: "Do NOT do new web research unless a specific claim is missing — assemble and draft from cache."

**When this pattern fits:**

- Any spec sheet, comparison report, or multi-source briefing that needs breadth of sources more than depth per source
- Vendor evaluation documents where official docs + pricing form the bulk
- Research where blocked/missing sources are acceptable noted-limitations rather than blockers

**When it does NOT fit:**

- Research that requires active verification against running systems (can't be done from cached docs)
- Projects where the research agent also needs to produce working code or config from what it finds
- Single-source queries that one short web_extract answers — a two-phase pipeline is overhead for those

**Pitfall — partial cache is not partial evidence.** A research agent that cached 27 sources but never wrote the deliverable still produced 27 verifiable citations. The writer reads those cached pages directly and cites them — it does not need the research agent to have summarized them first. Accept the research output as `accepted_partial` (cached sources accepted; unfinished deliverable not) and pass only the cache paths forward as the accepted artifact.

### 3n. Kanban worker protocol violation — exit-rc=0-without-completing pattern (validated)

When a kanban-dispatched worker (e.g. `wiki-researcher`, `deep-researcher`) exits with
`rc=0` and `protocol_violation=true` — the worker's process ended cleanly but it never
called `kanban_complete` or `kanban_block` — on **two or more** consecutive attempts,
treat this as a structural failure, not a transient glitch:

1. **Do NOT keep re-dispatching the card.** The worker will consume retries (default 3),
   burn tokens on each attempt (each one pays full per-turn cost), hit the
   protocol-violation limit, and give up — every time. The failure is a SOUL/contract
   mismatch in the specialist profile, not a runtime hiccup.
2. **Take ownership of the card immediately.** Call `kanban_complete` with a summary
   explaining that the actual work was performed outside the kanban lifecycle (the
   profile is non-functional for this task type). This prevents the dispatcher from
   spinning more failed retries.
3. **Dispatch the work as a direct `delegate_task` subagent instead.** The subagent
   has no lifecycle contract to violate — it just runs and returns its result. Repeat
   the full contract in `goal` and `context` (no kanban card body transfer).
4. **Verify and report independently.** After the subagent returns, reproduce its
   evidence (file exists, commit pushed, test passed) yourself. Complete the kanban
   card with the actual outcome, not the dispatch summary.

**Pitfall — late [kanban] give-up notification vs. a subagent already in flight:**
The dispatcher may notify `Task X gave up` while your fallback subagent is still
running. The notification is an automated status report, not a request to re-create
or re-dispatch the task. Check the card's `runs` array first: if *all* attempts were
protocol violations and you already have a subagent mid-flight, the correct action is
simply to wait for the subagent and then complete the card. Never recreate a task
whose card you already intend to close.

**Scope this by worker profile, not by task body.** Some profiles (e.g.
`wiki-researcher`) show this failure across ANY task they touch — do not waste time
trying different task shapes on the same broken worker. Others may fail only on
specific task shapes; check the prior attempt history before concluding it's
profile-wide.

### 3p. SOUL.md/identity file rewrite with size compression (validated)

When the user asks to rewrite or compress an agent SOUL.md (or any identity/persona file), use a two-pass strategy with staged activation. The original file may be 36KB+ and the target 8-14KB — honest compression floors outrank size targets; never delete or weaken a rule to hit a number.

**Pass 1 — zero-loss floor finder:**
- Contract: rewrite preserving 100% of rules. Compress prose to tight imperative bullets, collapse tables to inline lists, merge duplicate statements. Keep every condition, exception, threshold, and mapping.
- Use a distinct staged filename (e.g. `archive/SOUL.md.staged-v1`) — NEVER touch the live SOUL.md.
- Pin near-verbatim sections in the contract: the prime-directive blockquote ("Do not do the work when the work can be delegated...") and the voice/register rules (15 voice rules, register exceptions, slang examples). These are behavior-dense; only light tightening (strip empty prose, fix §-numbered refs to section names) is allowed.
- Require a RULE-COVERAGE CHECKLIST: every distinct rule in the original mapped to (a) preserved location/wording, (b) compressed form, or (c) DROPPED+reason. No unmapped rules, no silent approximations.
- Accept as found: if the zero-loss result is 25-30KB, that IS the honest floor. Record it and proceed to pass 2.

**Pass 2 — aggressive delta compression:**
- Read the pass-1 output as a rule inventory completeness map. Rebuild from the ORIGINAL backup (not from pass 1, which may have been conservative) to produce the second draft.
- Contract: target a hard size band (e.g. 10-14KB). Rules may become one-liners, examples may be collapsed or cut if the rule states the behavior explicitly, anti-pattern tables may become a compact list of pattern→failure pairs.
- Near-verbatim sections REMAIN near-verbatim regardless of band pressure.
- Require a DELTA-COVERAGE CHECKLIST: every rule from pass 1's inventory mapped to (a) its compressed form in pass 2, or (b) CUT with justification AND the exact semantic content lost. Silent drops are failures.
- Use a NEW distinct staged filename (e.g. `archive/SOUL.md.staged-v2`).
- If the aggressive pass also misses the band (e.g. 23KB), report the honest floor — never secretly weaken rules.

**Staged activation protocol:**
- Write ALL intermediate files to an archive/ directory under the profile's home. Never delete a prior staged version until the new one is user-approved.
- Verify every delegate claim about file sizes and checksums on disk yourself. A subagent's "file was replaced by an external actor" is a self-report until you grep md5sums.
- Present the checklist(s) to the user for review before any activation. Offer a side-by-side comparison with justification when multiple versions exist.
- Activation = copy the approved staged file over the live SOUL.md. After activation, verify the new file loads correctly (e.g. start a new chat turn with `/test` or confirm the gateway processes it without error).
- Document the archive structure: original backups (`SOUL.md.bak-<YYYYMMDD-HHMMSS>`) + staged versions. The original, live SOUL.md is never touched by the delegate — only staged files.

**Pitfall — multiple independent compression agents can produce race conditions:** if a different session/actor also rewrites SOUL.md (e.g. a Claude instance running independently), the orchestrator's staged file may refer to a state that's already been overwritten. Always check the live file's md5 before activation and note the discrepancy to the user.

### 3r. Known-broken dispatch path — skip to working fallback on first attempt

When memory or the skill library explicitly documents a dispatch mechanism as
persistently broken (e.g. "Kanban worker-spawn venv broken; on crashed cards,
take over and dispatch via delegate_task subagents"), do NOT attempt the broken
path on a new task. Go straight to the documented working fallback on the first try.

This is distinct from §3n (protocol-violation retry cap, which waits for 2+
failures before intervening): a known-broken mechanism does not earn the right to
fail the same way twice. The documentation itself IS the evidence that attempting
it wastes a user turn. When the fallback is `delegate_task`, write a single
self-contained contract with the same substance the kanban card body would have
had, and dispatch directly.

**The `-z` print-mode trap:** a kanban-mode profile (oracle, any profile with
`kanban_mode: true`) routes `hermes -z` through the kanban lifecycle, NOT as a
direct inline execution. If the kanban spawn path is documented as broken, using
`-z` on such a profile is an indirect attempt on the broken path — it creates a
stuck card and wastes a turn. Preflight the target profile's config.yaml for
kanban settings before using `-z`. When kanban-mode + broken spawn is the state,
skip `-z` entirely and dispatch via `delegate_task`.

### 3q. Hermes profile config-change contracts (model / tools / SOUL.md edits)

When the work is changing Hermes profiles themselves (default model, reasoning
level, tools list, SOUL.md routing sections), route to **daedalus** (its domain:
config/SOUL.md/model changes, rollback-safe) with a contract that demands:

- **Backup first:** `config.yaml.bak-<date>-<purpose>` in place before any edit; leave
  the .bak files after (rollback path).
- **Patch only the named keys.** Contract names the exact target state (e.g.
  `model.default` + `agent.reasoning_effort`) and forbids touching siblings
  (`fallback_model`, existing `agent.*` keys, tools, approvals). A wholesale file
  rewrite loses something silently.
- **Read-back verification:** config read back + YAML parse, SOUL.md section present,
  per-profile report.
- **Tool-declared + authenticated gate for any CLI a SOUL.md instruction depends
  on.** A routing instruction naming a CLI is aspirational unless (a) the tool is in
  the profile's config tools list and (b) the CLI authenticates in that profile's
  environment. Contract must report gaps on both axes; do not let the worker add
  auth or tools beyond scope — gaps get reported to the user.
- **Model slugs verbatim, resolution separate.** Keep the user's exact slug (e.g.
  `gpt-6-sol`) in the contract — never normalize or "repair" it. A live resolution
  probe is optional and separate; if auth blocks the probe, the slug is flagged
  unverified, not silently assumed valid.
- **No gateway restart** unless the user asked; no touching the other profiles (the
  independent-reviewer profile is deliberately excluded from coder-profile changes).

### 3r. User correction → verify immediately, don't explain

When the user asserts a factual disagreement — especially about repo ownership, URLs,
accounts, or anything you can verify against the live system — **drop your reasoning
and verify the fact in the same assistant turn**, not with a clarifying question,
not after explaining your old assumption.

Pattern:
- User says "this IS NOT repo X, it's repo Y" (or any factual correction).
- Do NOT respond explaining why you thought otherwise, the history behind it, or
  what the user may have told you earlier — that costs a full turn and the user
  restates the same correction in the next one.
- Run the appropriate read-only check immediately: `gh api repos/Y`, `git ls-remote`,
  check fork parent metadata, or any tool that settles the fact against the live system.
- Report what you found. Adjust your plan.

Why: three distinct costs come from explaining rather than verifying.
- **Turn cost:** each explanation round-trip adds a full assistant turn while the
  correction stalls. Observed: 4+ correction repetitions in one session.
- **Trust cost:** explaining a wrong assumption reads as defensive reasoning, even
  when the intent is transparency.
- **Relevance cost:** the user's fact is the authority for this task; the system's
  state is the authority for verification. Your prior reasoning has neither. When
  they disagree, drop the reasoning and check the system.

"The same turn" means: receive the correction → call a tool in the same assistant
response. Not after asking "can you clarify?" Not after explaining. Verify.

## 3s. Cascading batch handoff to external coding agent (validated pattern)

When the orchestrator produces a ticket set, dispatches a first wave to subagents,
but the remaining tickets are best consumed by a different coding agent (Claude Code/t3code,
Codex CLI) — because capacity is better spent there, the user prefers to run the agent
themselves, or the remaining work is more suited to that tool's multi-ticket
concurrency.

**Workflow:

1. **Produce the ticket set first.** Each ticket has: acceptance criteria, blocking
   edges, file scope, and verification gates. Each is self-contained — referencing others
   only by dependencies, not content.

2. **Wave 1: dispatch simplest tickets to subagents. Pick tickets touching completely disjoint
   files, with no on-disk dependency on other tickets, fitting a single subagent turn
   budget (~15-20 tool calls). Do NOT dispatch tickets sharing a file that a sleeper still
   producing.

3. **Verify and commit wave 1 yourself.** Run the full gate after each subagent finishes
   — the subagent's "it's green" is a self-report, not proof (§7). If a running subagent
   had uncommitted work reset mid-flight by a sibling commit, it may re-apply on its own
   — verify final on-disk state independently.

4. **Build the carry-forward prompt.** This one prompt is the contract with the next agent.
   It must be:
   - **Self-contained: zero conversation history, no assumed history.
   - Frontier-mapped: name done tickets with commit hashes, remaining tickets sorted by
     blocking edges, and what the next agent must not redo
   - Gate-exact: exact verbatim commands — `export PATH="$HOME/.hermes/node/bin:$PATH
     && npx vitest run && npx svelte-check --tsconfig ./tsconfig.json"` in one block.
     Never split `export` into a separate optional step — the agent will skip it.
   - Prohibition-heavy: no push, no merge to main, no branch switch, no rebase, no npm
     install, no work outside the repo. These are the top autonomous-mode footguns.
   - Deliverable-named: the output file and its format (e.g. `.scratch/<batch>/SUMMARY.md`
     with per-ticket status + commit hash + final test output tail).
   
   Start the prompt with `/implement-spec` (the skills slash command), then a
   "Context pointers" block. The skill handles frontier management, per-ticket
   worktrees, and merge coordination — the prompt only points it at the tracker
   and carries the env-specific paths and prohibitions.

5. **Handoff:** print the prompt in chat for copy/paste. Do not save to file — the user
   pastes it into the target agent. The user's first instruction must be the slash
   command.

**Morning-after:**
- After the batch completes, `/code-review <merge-base>` discovers the spec from the ticket
  files auto.
- Before merging: verify every ticket's acceptance criteria against the final diff,
  re-run the full gate, spot-check DROP'd tickets.

**Pitfalls:**
- **Split gate path.** Putting `export` on a separate line the agent must remember to run
  before the test command is the common failure mode — embed it in the gate block itself.
- **Resetting under a live subagent.** `git checkout --` on dirty files while a subagent
  is mid-commit doesn't stop the agent — it may recover, re-apply, and land its commit
  over your reset. Check git log + status after stopping all children.
- **Carry-forward bloat.** The prompt lists done tickets but the next agent also receives
  the full ticket set — mark done tickets explicitly so the /implement-spec frontier
  detection doesn't re-pick them. The done marker goes in the ticket file itself.

## 4. Build a self-contained delegation contract

### Kanban task body size limit (streaming timeout)

`kanban_create` bodies over ~8K tokens (roughly 24K chars of raw text) cause the
stream to time out during delivery. The tool call is silently dropped — no task
created, no error visible. Keep the task body under 8K tokens. When the contract
exceeds this:

1. **Write the spec to a file first** in for-ui or your scratch directory.
2. **Create the kanban task with a short body** that names the file path and
the assignee/profile, plus acceptance criteria.
3. **Append details via `kanban_comment`** in follow-up calls, one moderate
chunk at a time.
4. **Or use `delegate_task` subagents** instead — their `context` field has a
separate delivery path that handles larger blocks.

Pitfall — creating a task with `triage=true` and a short body, then editing it
later, is NOT the same as creating with a full body: the triage-spec profile
may never get the detail. Write the file, create the card, comment the detail.

The subagent/specialist has **no conversation history** — pass everything it needs in
`context`: persona, working directory, exact deliverable, acceptance criteria
(measurable), evidence required, hard constraints, and an explicit DO-NOT list
(e.g. "leave Dockerfile/README to a following specialist"). Include the target's
env-file conventions so it picks sensible defaults (default DB path, bind port,
secrets only in `.env`/.gitignore).

**Name every infrastructure parameter that has a user-approved value.** For PVE host deployments (CTs, VMs), the subagent may default to local-lvm even when the user approved a different storage — always state the storage backend, privileged/unprivileged, IP assignment (DHCP or exact static), disk size, and features explicitly in the contract. Do not assume the subagent will inherit the user's preference from context. A subagent that picks the wrong default produces a working artifact that violates the approved spec — caught only by post-build spec-compliance verification (§7c).

**When the user provides the specification as an uploaded file** (e.g. a pasted
markdown document with detailed requirements), use the file contents **verbatim**
as the kanban task body. The file IS the spec the user wants executed — do not
re-explain, re-shape, or summarize it. The user wrote it for the specialist, not
for you. Add only a title, assignee, and explicit acceptance criteria derived from
the file's own requirements; the body is the file itself.

**Toolchain preflight before dispatch:** When the contract expects a specific compiler,
interpreter, or builder (node, npm, python, go, rustc, etc.), verify it is on the
subagent's default PATH *before* dispatch. The subagent inherits a clean shell profile
— it does NOT carry the parent's modified PATH, nvm/pyenv/pipx paths, or user-local
`~/tools/*/bin` locations. The fix: either install the tool to a standard location
already on PATH, or pass the exact `export PATH=...` line in the `context` so the
subagent can call it on its first shell turn. A subagent that immediately hits
"command not found" wastes its iteration budget rediscovering what the parent already
knows, and there is no automatic PATH inheritance from the orchestration session.

**System-library-dependent tool fallback.** A Python library may be pip-installed
but fail at import because its C extension depends on system shared libraries
(e.g. `libpango`, `libcairo`, `libgobject` for `weasyprint`). When `pip install`
succeeds but `import` raises `OSError: cannot load library`, the system deps are
missing and `apt-get`/root may not be available. Preflight the import, not just the
install. For PDF generation specifically, the pure-Python fallback is **fpdf2**
(`pip install fpdf2`) — zero system dependencies, Helvetica core fonts match the
Arial-class sans used in resume/business templates, and en/em dashes work in
Latin-1. Pass the exact working tool name and version in the delegation contract
so the subagent does not re-discover the failure.

**SSH identity file accessibility preflight.** This Hermes installation runs
inside a Docker container where the terminal's `~` resolves to the profile home
(`.../profiles/<name>/home/.ssh/`) while the SSH client reads from
`/home/hermeswebui/.ssh/` (the system user's getpwuid home — confirmed by
`ssh -v` showing `Offering public key: ... agent` from files under that path).
Before dispatching work that depends on SSH access to remote hosts:

1. Verify the identity file exists where SSH looks: `ls /home/hermeswebui/.ssh/id_*`
2. If missing but present in the profile home (`ls ~/.ssh/` from the terminal),
   copy it — do NOT assume SSH will look there:
   ```
   cp ~/.ssh/id_ed25519* /home/hermeswebui/.ssh/
   chmod 600 /home/hermeswebui/.ssh/id_ed25519
   ```
3. Verify connectivity before dispatch:
   ```
   ssh -o BatchMode=yes -o ConnectTimeout=5 root@<host> hostname
   ```

This is a permanent profile-isolation artifact of this installation, not a
transient error. The copy remains in effect across sessions (the file is
persistent). Subagents also inherit this constraint — they share the same
`getpwuid` home and will need the key at `/home/hermeswebui/.ssh/` to
authenticate.

### 4a. Pre-dispatch spec-consistency validation for user-provided build specs

When the user provides a build specification (multi-step shell script, Ansible playbook, config template set) and expects a full deployment, do NOT dispatch it directly to a builder without first validating the spec's internal consistency. The build agent burns its iteration budget resolving bugs in the spec itself that cost the orchestrator minutes to catch.

**Protocol:**

1. **Syntax-check every script** — `bash -n` for shell, `python3 -m py_compile` for Python, `ansible-playbook --syntax-check` for Ansible, `yamllint` for YAML.
2. **Exercise specific logic in isolation before dispatch.** When the spec contains a loop, conditional branch, sed regex, or encoding/decoding chain known to have a history of transcription errors (ROT13, base64, compression chains, two-digit-zero-padded `seq` loops, hex dumps, UUID generation), run the exact suspicious snippet in a temp directory with the spec's exact inputs. Verify against expected outputs. **Test idempotency** by applying the fix twice against a fixture that includes BOTH clean inputs AND already-corrupted inputs (the shape the original bug produced) — a sed that double-matches a previously-rewritten string (e.g. `Port 22` → `Port 2220` → `Port 222020`) only surfaces under the second application. Assert the output is identical after the second pass, proving no regressive double-match on re-runs.
3. **Fix and disclose.** If a bug is found — always a transcription error (`seq -w 0 9` producing single-digit indices when `-file07` is expected, a missing `$` prefix on a bash variable expansion, a wrong table/column reference) — fix the spec before dispatch, document the fix in a comment in the script itself, and disclose it to the user in one sentence. Never fix silently. Never debate the spec with the user before fixing a clear transcription error; the user's intent was correct, the transcription was not.
4. **Write a standalone validation script in scratch** (`${TMPDIR}/hermes-verify-XXXXXX/`) that composes and runs all isolated checks, and exits non-zero on any failure. Run it once and confirm it passes before dispatching.
5. **Do NOT send a spec containing known bugs to a builder.** A builder that hits the same bug will either (a) waste its iteration budget debugging, (b) blame the user's spec and block, or (c) produce a working artifact that violates the user's intent. All three are worse than the fix-in-place.

**Pitfall — "the spec IS the spec":** The user-provided spec is authoritative for intent, but transcription errors (from the user's clipboard, OCR, or manual retyping) happen. A bug that makes the spec unsolvable (no level 4 password reachable, impossible arithmetic) must be fixed. A cosmetic difference (different wording in a banner, different whitespace) must NOT be fixed — preserve verbatim what the user wrote. The test is: *would this bug prevent a correctly-executing player/human from reaching the expected next state?* If yes, fix and disclose. If no, preserve verbatim.

**Scope:** Apply this validation to:
- Multi-step shell scripts that create artifacts, users, filesystems, or services
- Ansible playbooks the user wrote or pasted (not repo-checked)
- Configuration templates with variable substitution
- Any script where a silent bug would waste a full build cycle

## 5. Dispatch and monitor without burning context

- Dispatch via `delegate_task` (runs in background; the result re-enters the chat on
  its own when done — do not wait/poll for it).
- **Never re-dispatch onto a directory a prior dispatch may still be writing.** If a first
  dispatch hasn't re-entered yet and you're about to re-send it, STOP first:
  `ps aux | grep -E 'codex|claude|delegate'` for a still-running implementer on the SAME
  path. Asynchronous completion can lag the underlying CLI's actual exit, so a "no result
  yet" is not proof the implementer is done. Two implementers on one directory = a write
  race (last-writer-wins corruption). Kill the redundant one (`kill <pid>`) to freeze the
  tree, then independently re-verify the on-disk state (re-run the gate) before continuing.
- **Model inheritance: delegate_task children run on the PARENT model, not their own.** When
  you pass `tasks=[{goal: ..., context: ...}]`, every subagent inherits the orchestrator's
  model — there is no `model` field on `delegate_task` tasks, so you cannot pin a child to
  a different model via the delegation contract alone. The child genuinely runs; it just
  runs on the wrong model. This is a fundamental API limitation, not a config issue.
- **Default backend rejects unknown contract fields.** Fields like `goal_note` and any
  non-standard key not expected by the `'default'` delegation backend cause the entire
  dispatch to fail (error: `this session's delegation backend is 'default', which does
  not take '<field>'`). The `output_schema` field IS supported — pass it to enforce
  structured returns — but omit every other non-standard field. If you see this error,
  strip the offending key(s) and resend the exact same contract; no other changes needed.
  If you need work produced by a specific model (e.g. "generate Kimi K3 designs"):
  - Drive that model's API directly from Python (`urllib.request` / `requests`) in
    `execute_code` or a standalone script — see the execute_code timeout pitfall below.
  - Use a coding-agent CLI (Codex/Claude) pre-configured for that model.
  - Configure a specialist Hermes profile pinned to that model and route through it.
  Do NOT assume a subagent's output came from the model you described in its goal — the
  contract cannot enforce it. When provenance matters, require model-output evidence
  (response excerpt, token count) or call the API directly yourself.
- Anti-poll rule (the expensive failure mode): tailing the live transcript
  (`~/.hermes/profiles/<profile>/cache/delegation/live/<id>/task-N.log`) is only
  permitted as **one** read-only heartbeat check per material delay, and it is
  *interim evidence, never completion proof*. After that single check, STOP doing
  `sleep`+`tail` loops — each one re-sends the whole conversation and burns tokens,
  and the async completion event is the only authoritative signal. Wait until it
  re-enters. (Cross-ref: `specialist-response-delivery` §"Orchestrator handoff".)
- Do not answer automated continuation cues with final-style "waiting" summaries;
  report only material transitions (dispatched, result received, revision requested,
  approved, blocked).

- **Direct terminal background dispatch for long-running CLIs.** For review-only,
  build-only, or long-running CLI calls (Codex, Claude, etc.) that just return text
  and modify no files outside their worktree, dispatch directly as a background
  terminal process instead of wrapping in a subagent:

  ```python
  terminal(
      command="cd <worktree> && claude -p ... > /tmp/out-<id>.log 2>&1",
      background=true, notify=true, timeout=600
  )
  ```

  - Zero subagent overhead (no session creation, no context amplification).
  - `notify=true` sends one notification when the process exits — do not poll.
  - Read the output log file after notification, never before.
  - **Batched multi-review pattern:** chain multiple independent CLI calls into
    ONE background command, each writing to a separate output file, so the round
    completes under a single notify:

    ```python
    terminal(
        command="cd /tmp/wtA && claude ... > /tmp/review-A.log 2>&1; "
                "cd /tmp/wtB && claude ... > /tmp/review-B.log 2>&1; "
                "cd /tmp/wtC && claude ... > /tmp/review-C.log 2>&1",
        background=true, notify=true, timeout=600
    )
    ```

    Each review's output lands in its own file. After notification, read each one
    independently. This avoids N separate notification floods for N parallel reviews.

  - Only use when: the CLI call is self-contained, makes no file changes you cannot
    verify independently, and the work would not benefit from subagent isolation. For
    multi-step logic, state changes, or anything that modifies files and needs
    re-verification, use `delegate_task` subagents instead.

## 6. User progress queries on running tasks and kanban crashes

### User progress queries

When the user asks for progress on a dispatched kanban task...

When the user asks for progress ("what's the update on this", "give me progress", "give ma persent"), give a **quantified percentage estimate** — not a vague "it's running" or "checking now." Protocol:

1. **Read `kanban_show` first.** If `status: running`, check the run's events for heartbeats (typically 1/min). For a crashed task, the run shows `blocked` with failure events.
2. **Estimate from observable artifacts.** Heartbeat count × expected time per step vs total scope. For multi-section work, which sections have been visited (e.g. "fetched 2 of 10 guide files, visited 4 of 17 profiles" → ~25%).
3. **Check for completion.** If the log ends with "Task complete" or `kanban_show` shows `status: done`, deliver the result immediately, not "still running."
4. **Be honest about surface constraints.** This chat cannot push updates every N seconds. Report what you have when asked, explain "this surface delivers only on my turns, so check back when you'd like another snapshot."
5. **If genuinely mid-run with no meaningful estimate** (just started, no heartbeats yet), state what you observe ("dispatched 1 min ago, initializing") rather than a bare "running."

The estimate comes from the run log on disk; see §5c for locating and extracting kanban worker output. This replaces the old pattern of saying "still running" and waiting — the user wants evidence-informed progress, not an open-ended query.

### Crashed kanban task: second-query response protocol

When a user asks "what about now" or "can you check again" after you've already
investigated a crashed kanban task — and the task was unblocked between queries —
the three-result protocol for follow-ups prevents repeating work:

1. **Fast check first.** `kanban_show` + `find` the worker log in
   `~/.hermes/profiles/<profile>/cache/.logs/`. If the retry is still mid-run, report
   "dispatched N seconds ago; awaiting result" and stop — do not re-read the log or
   re-trace the config.
2. **If crashed again:** compare the new crash against the prior ones. Same error
   at the same stage means the unblock/re-dispatch was a no-op fix. Report "crashed
   again with the same error; the unblock was ineffective because the root cause is
   structural, not transient" — then propose the next diagnostic step, not another
   unblock.
3. **If a new error appears:** report the new error text and proceed with fresh
   diagnostics targeting that specific symptom.

**Never unblock a second time without changing something** (env, config, model,
credentials). A bare re-unblock is indistinguishable from the dispatcher's own
retry logic and will crash the same way.

See `references/kanban-model-startup-crash-diagnostics.md` for the full diagnostic
workflow including the session's discovery that the exact worker command succeeds
from a clean shell but fails when spawned through the gateway's environment.

## 7. Verify specialist claims independently

Subagent reports are **self-reports**, not verified facts. For anything with
external side effects (files written, container running, upload succeeded), verify
yourself before telling the user: boot the app and `curl` it, stat the file, read
back the output. A specialist claiming "it runs" is not proof it runs.

### Exact-artifact contract gate

For response-only deliverables with a literal output contract, inspect the returned
artifact itself before accepting it. Do not accept a specialist's `complete` status,
summary, or claimed test count as evidence. Check mechanically and semantically that:

1. every fixed identifier, header, field name, default, and ordering from the user
   specification is preserved exactly;
2. the artifact is complete rather than truncated, summarized, scaffolded, or replaced
   by a different input model;
3. safety-critical paths are real implementations, not placeholder loops or tests
   that unconditionally pass;
4. configuration, API behavior, persistence, locking, retries, verification, and
   error handling are mutually consistent;
5. claimed local validation actually ran against the returned artifact, with exact
   commands and outcomes; and
6. unverified external integrations remain explicitly unresolved.

If any fixed contract element is changed or omitted, return `revision-required` with
specific failures. Never synthesize missing implementation yourself and never deliver
an incomplete artifact merely because it is long or the specialist reports success.
For large returned artifacts, retrieve the complete stored result and inspect the
omitted middle before evaluation; a head/tail preview is not a deliverable.

For very large response-only scripts, require the specialist to assemble the artifact
in an ephemeral isolated file, run syntax checks and deterministic offline tests against
that exact file, inspect the complete file for truncation/placeholders, and delete it
before returning. A summary preview or async result marked complete is never enough.
If the output contract forbids artifacts in the user's workspace, distinguish that from
an ephemeral specialist-only validation file and state the distinction explicitly.

When an implementation depends on a vendor API whose version is supplied, route a
read-only API-contract research stage before implementation whenever endpoint paths,
request fields, permissions, or response selectors are uncertain. Pass the verified
contract to the implementer, while preserving fail-closed behavior for deployment-
specific fields (such as custom user fields) that official versioned evidence does not
support. Do not let the implementer replace the user's source data model with a
convenient fixture schema or claim broad self-test coverage from placeholder cases.

Beyond "is the file there", check **provenance** for deliverables that must come
from a specific model or CLI: require captured model-output evidence (non-empty
response, real token count) and do NOT ship a subagent's hand-authored substitute
for a failed model call. See `references/multi-pass-profile-audit-contract.md` — 6-pass audit contract structure
- `references/orchestrator-dispatch-pitfalls.md` for the
the substitute-output trap and for recovering a stale `~/.hermes/.env` API key from the
running process environ when the provider returns 401.

> **Integration bugs only surface under live container testing.** Unit tests
> exercising each source in isolation cannot detect poller-registration bugs
> — e.g. a `_sources()` factory that lists a source twice and another not at
> all, causing the poller loop to silently drop an entire data channel. These
> are real defects (a missing dashboard section) that all unit tests pass
> through. After unit-test green on a multi-source polling app, always run a
> full container poll cycle against mock upstreams and inspect **every
> section's pill value** — not just the aggregate dashboard load — to confirm
> every source was actually registered, polled, and rendered.

### Audit-style acceptance gate verification

For response-only audit/review deliverables returned via delegate_task (security
audits, compliance reports, coverage assessments), run a structured checklist
against the specialist's return BEFORE accepting it. The specialist's `complete`
status and the delivery notification are not the acceptance gate — your own
verification is.

Run these checks against the on-disk deliverable (extracted via JSON field or
read from the stored summary file — see §3l for recovery techniques):

1. **Coverage checklist** — if the contract required a coverage map
   (e.g. "DNS records: COVERED", "TLS/SSL: COVERED"), verify every item
   in the checklist received a judgement (COVERED/PARTIAL/UNKNOWN), not
   silently dropped or aggregated into a vague parent category.
2. **Doc links per finding** — every tiered finding must cite an authoritative
   source URL fetched on the audit date. Verify the link format (protocol +
   domain + path) is real, not a generic search URL or a plausible-sounding
   but fabricated path. When the contract explicitly required
   "doc-verified find" language, check that the finding asserts a doc check
   occurred and names the doc.
3. **Verbatim values** — security findings must quote the exact API/CLI value
   observed, not a paraphrase. Reject any finding that describes rather than
   quotes (e.g. "TLS is set to a modern version" instead of
   `"min_tls_version": "1.0"`).
4. **Read-only assertion** — for a read-only audit contract, verify the
   deliverable explicitly states that no mutation endpoint was called
   (e.g. "No non-GET request was sent: confirmed"). Absence of this assertion
   is a pass-through failure regardless of how correct the rest looks.
5. **Dated source URLs** — confirm each cited URL was fetched on the audit
   date (the deliverable should say so or the `evidence` field should).
   Stale documentation is the most common single-point failure in security
   audits.
6. **Unverified findings honestly labeled** — items the specialist could not
   determine (API 403ed, endpoint blocked, no live target) must appear in
   a distinct "Disputed/Unverified" section, not silently omitted or squeezed
   into a COVERED status with a caveat.

**Apply this gate before any synthesis or forwarding.** If the deliverable
violates any of the above, return `revision-required` with the specific
check that failed and the exact violation. Never forward a raw audit
deliverable that has not passed this gate, and never accept a specialist's
"all checks passed" assertion as a substitute for your own re-check.

When the deliverable passes every check above, you may accept it. The checks
are not negotiable for audit-class work — a deliverable that fails #4
(read-only assertion) or fabricates doc links (#2) is a failed deliverable
regardless of how many correct findings it also contains.

### Code-block placeholder integrity check

Code blocks returned by specialists may contain **literal masked placeholder values** (`***`, `Bearer ***`, `XXXXXXXX`, `PASSWORD_XXX`) where a valid variable reference, path, or configuration value is expected. This is NOT a redaction surface — the script will fail at runtime if the mask is not replaced with the intended reference.

**Before accepting** any code block that contains credential, API-key, or channel identifiers:

1. Determine whether the value is a **variable reference** (`$AUTH_KEY`, `{{ .Env.API_KEY }}`), a **placeholder that needs real value substitution** (`your-api-key-here`), or a **broken literal mask** (`***`).
2. Require the specialist to supply a valid syntax reference (variable name, env var, config path) — never accept literal asterisks as a code-block value.
3. Fix the broken mask yourself only when it is mechanical: a single char-level substitution where the intended variable name is unambiguous from context (e.g. `$AUTH_KEY` was clearly intended). Report the fix in one sentence. If the intended reference is ambiguous, return `revision-required` — the specialist must supply the correct form.

**Example failure:**
```bash
# WRONG — literal redaction breaks the command
tf_curl_cmd+=(-H "Authorization: Bearer ***")

# RIGHT — variable reference the user populates
tf_curl_cmd+=(-H "Authorization: Bearer $AUTH_KEY")
```

The root cause: the specialist applied a display-time redaction convention (masking secrets in output) to a code block that the user needs to EXECUTE. A code block is executable text, not display output — masking it breaks its purpose. The contract should explicitly instruct advisory profiles to produce code blocks with valid variable references, not masked literal values.

### 7d. Post-completion defect recovery — no review lane available

When acceptance verification (§§ 7a–7b) reveals defects in a kanban worker's
deliverable, but the task was completed directly (status `done`, never submitted
via `kanban_request_review`), the standard review lifecycle is unavailable:

- **`kanban_request_changes` will fail** — it requires the task to be in an
  active review run. The error is `could not request changes for <id>: task
  is not in an active review run`. This is a hard API constraint, not a
  transient glitch.

**Fallback flow:**

1. **Comment on the original card** so a human or another agent can trace the
   revision chain:
   ```text
   kanban_comment(task_id="<original>", body="Defects found: ...")
   ```
2. **Create a new child task** gated on the original (`parents=[original_task_id]`).
   The follow-up contract must:
   - State where the base deliverable lives (path to the saved file from the
     worker's session, or what the original card delivered).
   - List **exactly what to fix** and **what must stay unchanged** (passwords,
     scope, ports, package versions) to prevent scope creep.
   - Include the full acceptance criteria — the follow-up worker inherits only
     the fix contract, not the original task body.
3. **Do NOT re-dispatch the original card.** A `done` card stays closed.
   A new child creates a clean audit trail.
4. **Verify the revision independently after it returns** — the follow-up
   worker may misinterpret the fix scope.

**When to skip the fallback:**
- Defect is cosmetic or build-agent-survivable (the executing agent will resolve
  it without the fix). Document as an accepted limitation.
- Defect only surfaces in environments the deliverable won't run in.
- Original deliverable was never used (objective cancelled). Close without
  revision.

### Spec-compliance verification after build dispatch

When a build/implement subagent returns (CT creation, VM provisioning, config deployment, service install), do not accept just because "it works" or the service is healthy. Verify the result matches the **approved spec** parameter by parameter. A fully operational service on the wrong storage with wrong security settings is a spec violation, not a success.

1. **Re-read the approved spec** — the exact parameters the user approved (storage, privileged/unprivileged, IP assignment, disk size, features, RAM, CPU). Do not rely on memory of what was said.
2. **Query the live state** of each parameter independently (pct config / qm config for PVE VMs/CTs, systemctl/service status for services, curl for web UIs, stat/df for filesystem checks).
3. **Compare each approved parameter against the live value.** For PVE LXC: rootfs storage location, privileged flag, IP/DHCP, core/mem/swap, features (nesting, keyctl, fuse), onboot.
4. **Classify deviations:**
   - **Blocker** — violates user's explicit instruction, creates security exposure (privileged vs unprivileged), uses wrong storage that affects other workloads' capacity, exceeds agreed scope. Must be reported to the user; never accepted silently.
   - **Risk-elevating** — not strictly prohibited but materially changes blast radius or recoverability (e.g. creating on a nearly-full thin pool instead of the dedicated storage with abundant free space). Flag the risk explicitly with the numbers.
   - **Cosmetic** — harmless difference from spec (DHCP→static for a service that benefits from a fixed URL, slightly larger disk) that doesn't affect security, capacity planning, or any explicit constraint. Note but don't block.
5. **Present deviations clearly** — a short bullet list with approved vs actual value, classification, and the practical impact. End with concrete options (accept as-is, fix specific deviations, rebuild) and let the user decide.

This is distinct from service-health verification (Phase 5b in `infrastructure-deployment-readiness`). Run spec-compliance BEFORE or alongside health checks: if the spec is wrong, the health doesn't matter.

### 7e. Empty-deliverable recovery — claimed-complete with nothing returned

When a kanban worker's `kanban_show` returns `status: done` with `result_len: 0` and
`kanban_attachments` is empty, the worker completed but left no deliverable — it likely
wrote only to the scratch workspace which was cleaned on task completion.

**Recovery protocol:**

1. **Confirm emptiness** — check both the run's `summary` (short outputs show here)
   and `kanban_attachments(task_id)`. If both are empty, the deliverable was never
   persisted to a durable field. The gateway log (`${KANBAN_HOME}/logs/${task_id}.log`)
   or the worker's session store (`state.db` in the worker profile) may still contain
   the deliverable text — see §5c/§5d for extraction before re-dispatching.

2. **Require text-in-return on retry** — when re-dispatching, add to the contract:
   "Return the complete artifact text VERBATIM in the final response DELIVERABLES
   field. Saved files in the workspace are NOT sufficient delivery — workspace files
   do not survive task completion."

3. **Three-attempt cap applies** — if the retry also produces `result_len: 0`,
   switch to `delegate_task` subagent dispatch (the subagent returns text in its
   final message, avoiding the kanban clean-path issue).

**Prevention in every text-deliverable contract:**
- State explicitly in the contract: "The complete script/report/spec text MUST
  appear in the DELIVERABLES field of the return message. Saved files are NOT
  sufficient delivery."
- This applies to any deliverable whose primary value is the content itself
  (scripts, reports, specs, documentation, configs). Binary/compiled deliverables
  attached via `kanban_complete(artifacts=...)` are the exception.

## 5a. User-requested close monitoring (babysit mode)

When the user explicitly asks to be walked through the process ("babysit it through
the whole process", "check back as you go", "keep me updated on progress"), the
standard async fire-and-forget pattern is insufficient. The user wants real-time
visibility into each stage of delegation work.

**Protocol for close monitoring:**

1. **Start a subagent, not just dispatch a kanban card.** Kanban cards are async — no
   progress until completion. `delegate_task` subagents return their summary when
   done; during the run you can observe but not continuously poll.

2. **Monitor the file output, not the subagent state.** The subagent writes work to
   a file in scratch or the workspace. Periodically (each 2-3 minutes of wall time,
   at most 3 checks) read the output file from disk to report progress. Do NOT read
   the live transcript — one heartbeat read is permitted per material delay, but
   `sleep`+`tail` loops burn context wastefully (see §5 Anti-poll rule).

3. **Report staged progress.** On each check-back, report what stage the work is in:
   - "Fetching sources (X of N targets contacted)"
   - "Writing section Y of Z"
   - "Verifying against acceptance criteria"
   - Use byte count growth of the output file as a rough gauge (e.g. "100 lines so far")

4. **When the subagent finishes, verify and deliver immediately.** Do NOT wait for
   the user to check again — the requested babysit ends with a complete, verified
   deliverable. Always run the acceptance gate yourself before delivering.

5. **Be honest about async limitations.** The agent only acts on your turns. If the
   subagent is mid-run and you have nothing new to report, say "still writing — will
   report when it finishes" rather than re-polling the transcript. The async
   completion event is the authoritative signal.

**When NOT to use this pattern:**
- The user just asks "what's the update" on something already dispatched — use §6
  (User progress queries on running tasks) instead.
- The task is trivially fast (<30s) — run it synchronously and deliver immediately.
- The user didn't ask for close monitoring — the default fire-and-forget pattern
  with verification at completion is the correct behavior.

## 5b. Print-mode dispatch to another Hermes profile (`hermes -z`)

When you need a **different Hermes profile** to act in print (non-interactive) mode —
e.g. routing to `argus` for a read-only audit, `scribe` for documentation — dispatch
directly via `HERMES_PROFILE` env + `hermes -z` rather than wrapping in a subagent:

1. **Write the prompt to a file** (long prompts cannot be inlined):
   ```python
   write_file(path="/tmp/<job>-prompt.md", content="...")
   ```
2. **Dispatch as background terminal with notify**, generous timeout for multi-pass
   work:
   ```python
   terminal(
       command="HERMES_PROFILE=<target> hermes -z \"$(cat /tmp/<job>-prompt.md)\" > /tmp/<job>-out.txt 2>&1",
       background=true, notify=true, timeout=5400
   )
   ```
3. **Read output after notification**: `read_file(path="/tmp/<job>-out.txt")`

**Key constraints:**

- **The target profile's gateway may be stopped** — `hermes -z` (print mode) boots the
  agent with the prompt and exits; it does not need a running gateway.
- **Kanban-mode profiles route `-z` to kanban, not direct output.** Some profiles
  (notably deep-research profiles like `oracle`, and any profile with
  `kanban_mode: true` or `kanban.enabled: true` in config.yaml) enter the kanban
  lifecycle when invoked via `-z` — they create a kanban card and exit without
  running the task. The card then needs the dispatcher to spawn a worker. When the
  kanban spawn path is broken on this host (see §3r), this creates a stuck card with
  no output. **Preflight:** check the target profile's config.yaml for
  `kanban_mode`/`kanban` keys before using `-z`. If kanban is enabled, skip `-z` and
  dispatch via `delegate_task` subagent instead.
- Set a generous timeout (5400s = 90 min for 6-pass audits). The agent runs until its
  response is complete; long multi-pass prompts can take many minutes of inference.
- The prompt must be **self-contained** — the target profile has no conversation history.
  Pass all paths, constraints, and the exact deliverable shape in the prompt itself.
- **Do NOT use this for state-changing work** (writes, restarts, deploys) that you cannot
  verify independently. Use `delegate_task` subagents instead — they offer isolation and
  lifecycle tracking.
- The output file lands on the orchestrator's host filesystem. Always read it from the
  path you specified, not from the target profile's home cache.

### 5c. Retrieving kanban worker output when the workspace path is inaccessible

When a kanban-dispatched worker completes and `kanban_show` returns only summary
metadata (title, body, events, runs, comments), the **worker's full deliverable
text is NOT in the kanban_show response** — only the structured metadata and the
run summary. The full session transcript, including the worker's final message,
may be in the kanban gateway's run log:

```
${KANBAN_HOME}/logs/${task_id}.log
```

On this host the log is at `/home/hermeswebui/.hermes/kanban/logs/${task_id}.log`
(can be confirmed via `find / -name '*${task_id}*' -not -path '/proc/*'`).

**The workspace path in the task body may not be accessible.** A task created by
an orchestrator on one host (e.g. the webui container) whose gateway runs on
a second host (e.g. the bare metal gateway host) will have a workspace path
like `/home/liam/.hermes/kanban/workspaces/...` — that path exists **only on
the gateway host** and will return "No such file or directory" from the container.
Always check the local accessible log directory first before assuming the
workspace is reachable.

**Extraction discipline:**
1. Confirm task completion by status in `kanban_show` (`status: done`, run
   `outcome: completed`).
2. Locate the log: run `find /home/hermeswebui -name '*${task_id}*'` to confirm.
3. Read the file — it is a full session transcript (terminal chrome, all tool
   calls, and the worker's final deliverable). The deliverable is typically the
   worker's last substantial response before `kanban_complete`.
4. Extract the deliverable cleanly: strip terminal box-drawing characters
   (`╭─╰│┊✔⚡`), control sequences (`\r\n` → `\n`), and the framework's
   `Resume this session with:` footer. The deliverable section is often preceded
   by "report header" markers (source count, date, author) and ends before the
   kanban lifecycle nudges.
5. Verify the extracted content against the task's stated deliverable — do not
   accept the transcript's closing summary as the deliverable; seek the actual
   report body.

**When NOT to use this technique:**
- The log file is accessible but huge (66KB+ for a 2m run). Only use when
  `kanban_show`'s summary is insufficient or the deliverable was longer than
  the summary field.
- The worker completed as `protocol_violation` (exit rc=0 without calling
  `kanban_complete`) — handle via §3n protocol instead (take ownership, dispatch
  as subagent).
- The deliverable IS in `kanban_show`'s `summary` field (short outputs). Check
  the run's `summary` first — it's free.

### 5d. Recovering kanban worker deliverables from the worker's session store

When a kanban task completes but `kanban_show` shows `result_len: 0` or a very
short summary — the worker's full deliverable was never written to the task's
result field. It may still be in the **worker profile's session store**.

  1. Identify the worker profile (the task's `assignee`).
2. Open the profile's session database:
   ```sql
   sqlite3 ~/.hermes/profiles/<profile>/state.db
   ```
3. Find the session by title (often matches the task title):
   ```sql
   select id, started_at, message_count from sessions
   where title like '%<task-keyword>%'
   order by started_at desc;
   ```
4. Find the last long assistant message. The deliverable is typically the last
   assistant message before the `kanban_complete` tool call:
   ```sql
   select id, role, length(content) from messages
   where session_id='<session-id>' order by id;
   -- Get last assistant message
   select content from messages where id=<msg-id>;
   ```
5. Write to a temp file, read it back, and verify it is the actual deliverable
   (not framework chrome or a status update).

**Separate from the gateway log (§5c):** The gateway log at
`${KANBAN_HOME}/logs/${task_id}.log` captures the full session with terminal
chrome and tool calls; the state.db approach gives you clean message content
without rendering artifacts.

**When to use:** the result field is empty OR you need the complete message
content that was truncated in the result summary. When `kanban_show` already
has the full deliverable in its `summary` or the task's run output, the
state.db is unnecessary overhead.

### 5e. Require durable file paths for file-based deliverables — prevention, not recovery

A kanban worker's **scratch workspace is deleted on task completion.** A worker that
completes with `result_len: 0` and a summary-only claim ("guide written") may have
described the deliverable in prose but never persisted it — the file does not exist
on disk. §5c/§5d recover lost text; this prevents the loss.

**Include in every contract that produces a file:**

1. **Specify an absolute durable path outside scratch** in the contract's deliverable field
   — a topical PARA dir: `/home/liam/Projects/<topic>/<file>`. Tell the worker to create the
   directory and write there.
2. **Require the worker to attach the file** via `kanban_attach(filename=...,
   content_base64=...)` — attachments survive workspace cleanup.
3. **Verify the file exists at the expected path before accepting** — read back first
   and last lines to confirm real content, not a stub.
4. **Reject any completion with a claimed file but `result_len: 0` and no attachment** —
   a summary alone is not a deliverable.

**Contract snippet to include:**
```
## Deliverable
1. Write the FULL output to /home/liam/Projects/<topic>/<file> (create the dir).
2. Attach the file to this task with kanban_attach (filename <file>).
3. The file must be complete before completing the task — the scratch workspace
   is deleted on completion.

## Acceptance criteria
- File exists at the specified path with real content (verify with read-back of
  first + last lines)
- File attached to this task via kanban_attach
```

**Scope:** every file-producing task — guides, reports, scripts, specs, docs.
Binary/compiled deliverables attached via `kanban_complete(artifacts=...)` are the
exception (they survive through the attachment mechanism itself).

### Model, provider, directory, and toolset pinning

When the one-shot must run under a specific model or work out of a specific directory, add flags to the invocation:

```python
terminal(
    command="hermes -z \"$(cat /tmp/<job>-prompt.md)\" "
            "-m moonshotai/kimi-k3 --provider openrouter "
            "--in /home/hermeswebui/.hermes/profiles/anvil "
            "-t file,mcp "
            "--ignore-rules --ignore-user-config "
            "> /tmp/<job>-out.txt 2>&1",
    background=true, notify=true, timeout=5400
)
```

| Flag | Purpose | Example |
|------|---------|---------|
| `-m MODEL` | Pin the inference model | `-m moonshotai/kimi-k3` |
| `--provider PROVIDER` | Which provider hosts that model | `--provider openrouter` |
| `--in DIR` | Working directory the agent sees | `--in /home/hermeswebui/.hermes/profiles/anvil` |
| `-t TOOLSETS` | Restrict available tools (comma-sep) | `-t file,mcp` for read-only file ops + MCP; omit for full toolset |
| `--ignore-rules` | Bypass the profile's SOUL.md constraints | Use for audit/review passes where the profile's own rules would block inspection |
| `--ignore-user-config` | Skip user config overrides | Combine with `--ignore-rules` for a maximally-unrestricted reviewer |

**Key discipline:** `--ignore-rules --ignore-user-config` are for **read-only audit/review
passes only** — you need them because the target profile's SOUL.md may prohibit reading
certain paths or require approval gates that block automation. For any state-changing
dispatch, omit these flags so the target profile's safety rules stay active. Enforce
read-only via `-t file,mcp` (no terminal tool, no code execution) plus an explicit
"never modify anything" instruction in the prompt itself.

**Model availability check before dispatch:** `grep -io 'YOUR-MODEL' /home/hermeswebui/.hermes/profiles/orchestrator/provider_models_cache.json` / `models_dev_cache.json` — a missing slug wastes the full timeout. Confirm the exact OpenRouter/API slug, not just the user's loose model name.

**Pre-flight capability check — target profile must own the required tools/credentials:** Before dispatching a `-z` job that depends on external API access (Gmail, Drive, GitHub, etc.), verify the target profile actually has the credentials and tools to do the work. This is NOT the same as verifying the profile exists or reads its SOUL.md — it's a concrete capability check:

1. **Tool check:** Does the target profile's `config.yaml` list the required toolsets? (e.g. `web`, `terminal`, MCP connectors). Read the file at `~/.hermes/profiles/<target>/config.yaml` and check `platform_toolsets` for the needed tools.
2. **Credential check:** Does the profile have filesystem-level credentials? Check for `google_token_work.json`, `auth.json`, `.env`, or any OAuth tokens in the profile's home dir. The orchestrator's own credentials are NOT visible to other profiles by default.
3. **Skill check:** Does the target profile have the skill you're asking it to load? Check `ls ~/.hermes/profiles/<target>/skills/` for the required skill name. The orchestrator's skills are NOT visible to other profiles.
4. **When capabilities are missing — split, don't force:** If the target profile can generate TEXT content but lacks API credentials (e.g. can draft email text but can't create Gmail drafts), split the workflow:
   - **Phase 1 — Text generation via profile:** Use `-z` to generate the text body with the drafting profile.
   - **Phase 2 — API call via orchestrator:** Use the orchestrator's own credentials to create the actual API artifact (Gmail draft, Google Calendar event, Drive file). The verified pattern for Gmail drafts:
     ```python
     from google.oauth2.credentials import Credentials
     from googleapiclient.discovery import build
     from email.mime.text import MIMEText
     import base64
     
     creds = Credentials.from_authorized_user_info(json.load(open('<token_path>')))
     svc = build("gmail", "v1", credentials=creds)
     m = MIMEText(body_text)
     m["To"] = to_addr
     m["Subject"] = subject
     draft = svc.users().drafts().create(
         userId="me",
         body={"message": {"raw": base64.urlsafe_b64encode(m.as_bytes()).decode()}},
     ).execute()
     # Read back to verify
     chk = svc.users().drafts().get(userId="me", id=draft["id"], format="full").execute()
     ```
     Always probe first (list drafts to confirm credentials work), create, then read back to verify.
5. **When the gap is fatal (no suitable path):** report the specific missing capability, not a generic "profile not working." Say "work-email-manager has no Gmail OAuth token" rather than "the dispatch failed."

**Pre-flight shortcut for trivial text-only drafting:** When the request is a short internal email with clear content and the orchestrator already has the drafting conventions loaded (salutation, closing, tone, body rules), skip the `-z` split entirely — generate the text inline and use the orchestrator's own credentials for the API call. The specialist split only pays off when the drafting requires domain research, policy confirmation, or iterative tone adjustments that benefit from a separate reasoning context.

## 6b. Email-draft delegation (work-email conventions + policy gating)

When the user asks to draft a **work email** (an inbound reply or a staff-facing note), route the drafting to the `professional-email-writer` specialist (do not write long-form copy yourself). Two rules govern this class:

> **† Host availability note:** `professional-email-writer` does not exist on this host. The actual drafting profile is `work-email-manager` (configured as a CLI-only profile on `deepseek/deepseek-v4-flash`, no kanban mode). However, `work-email-manager` lacks Gmail OAuth credentials — it can generate draft TEXT but cannot create Gmail API drafts. For short, convention-loaded emails where the orchestrator already has the drafting rules, use the direct path from §5b's pre-flight shortcut: generate text inline and create the Gmail draft via the orchestrator's own `google_token_work.json` token (ldecareaux@nomma.net, gmail compose scope). The probe→create→read-back verification pattern is required after every draft creation.

1. **Confirm policy/factual claims with the USER before dispatching.** If the email asserts organizational policy or facts (e.g. "is OneNote allowed?", "how to reach the Securly portal", what licensing a staff tool carries), never let the specialist — or you — invent the answer. Ask the user to confirm the correct answer first (offer likely options), then hand that confirmed content to the specialist as the authoritative input. Drafting from an unconfirmed guess is fabrication.
2. **Feed the user's work-email conventions into the contract.** Pass them explicitly in `context` (the specialist has no conversation history): salutation by rank for military recipients (e.g. "Sgt Kent", never a first name) or "Ms./Mr. LastName"; exact signature block `Liam Decareaux\nNOMMA IT` with no other title; **draft-only, never send**; short (3-6 sentences), warm and genuinely human, no em dashes or AI clichés; drop tech jargon for non-technical staff (e.g. translate "Entra ID joined" to "your school device, which is joined to our system").

Corrections cycle: the user will often refine the decision (e.g. "it's pre-installed on Entra devices so no sign-in," "just tell them to let me know"). Route each revision back to `professional-email-writer` with the exact change; verify the changes landed (and conventions held) before delivering. Fix signature-block errors in polish requests (e.g. a literal "From," line is not a valid signature — replace with the proper block).

### 6c. Targeted work-email artifact search (invite/link/credential extraction)

When the user asks to **find a specific thing** in their work Gmail (ldecareaux@nomma.net) — an invite, URL, credential, or old message from a known person or vendor — delegate to `work-email-manager` via `delegate_task` with a self-contained search contract. This is distinct from inbox triage (prioritizing threads) and email drafting (sending replies):

**Contract essentials:**

1. **Time window — start wide.** Default to at least 1 year; for historical invites/access grants default to **3 years.** The user will not enjoy a two-round "not found → extend" loop. A 90-day window is appropriate for recent notices, not infrastructure access grants or vendor invitations.
2. **Sender candidates + keywords in one contract.** List every plausible sender (dcooper@nomma.net, specific vendor domains, no-reply@hpe.com, etc.) AND a broad keyword set covering the platform/device names, invitation phrasings ("invited you", "welcome to", "activate your account", "credentials", "you've been invited", "accept invitation"), and related verbs (monitor, access, dashboard). The subagent will iterate over these — one broad query costs less than two narrow ones.
3. **For forwarded content depth.** The actual artifact may be in an email from a vendor that was forwarded BY the sender the user named. Check both the forwarder's body (excerpts/explanations) and search for the original sender's separate invite email. Example: Dane Cooper forwarded Duc Le's Aruba Central invitation — the actual invite link was in Duc's original message attached to the forward, but the standalone HPE invite email had the clickable URL.
4. **Output schema with structured extraction.** Demand `{found: bool, messages: [{from, date, subject, body_excerpt, snippet_of_action_needed}], search_summary: string}` — not a free-text summary. The structured format lets you extract concrete artifacts (URLs, community strings, IPs) directly.
5. **READ-ONLY — enforce in contract and tools.** `work-email-manager` is a draft-only profile; reinforce in the contract: "Do NOT send, reply, archive, label, or modify anything — search and read only." Include the output schema in the contract so the subagent must capture body excerpts, not just metadata.
6. **No auto-skip on first empty result.** If the subagent reports "no relevant messages found", the user may want a wider window, more senders, or different keywords. Re-dispatch with expanded parameters rather than concluding the item doesn't exist.

**When NOT to use this pattern:**
- The user wants inbox triage (prioritization + replies) — use `email-inbox-triage` or `gmail-inbox-triage` skills instead.
- The user wants a routine reply drafted — use §6b (Email-draft delegation).
- The user needs to send a message — use §6b, which always returns draft-only.

## 7. Read-only → approve → apply for mutated work accounts

For state-changing work on a connected external account (Gmail, Drive, calendar)
where the user requires approval before any mutation, split the delegation at the
approval gate: ONE read-only scan+proposal delegation, then (after explicit user
approval) a SECOND apply-only delegation with the exact approved mapping. Never
let one specialist scan-and-mutate in a single pass. See
`references/work-gmail-triage-pattern.md` for the validated two-phase template,
including the work-vs-personal Google token-path footgun on this host and the
exact-label apply discipline.

## 8. Multi-PR pipeline orchestration at scale

See `references/multi-pr-pipeline-orchestration.md` — state tracking format,
independent verification as throughput accelerator, Provenance Gate, review
verdict posting via `gh pr review`, raw-review transformation, pause-vs-continue
capacity table, and completion checklist additions. Load it when coordinating
multiple independent branches/PRs from one `origin/main`.

## Completion checklist

- [ ] Every assigned profile exists per `hermes profile list`.
- [ ] Each task has one owner and a measurable acceptance criterion.
- [ ] Delegation context is self-contained (no assumed shared history).
- [ ] Dependency chain is explicit (no stage starts before its prerequisite lands).
- [ ] I did ≤1 heartbeat check and did not poll the live transcript repeatedly.
- [ ] Before any re-dispatch, I verified no prior dispatch is still running on the same directory (and killed any redundant implementer).
- [ ] For close-monitoring requests: subagent in flight, periodic file-progress checks (≤3), verified deliverable at completion.
- [ ] External side effects verified by me, not just claimed.
- [ ] Kanban tasks have an explicit `max_runtime_seconds` (default 0 = instant timeout; set 900–1800 for most work, 300 for quick lookups, 3600+ for research/builds).
- [ ] When the contract requires external API access (Gmail, Google Tasks, Calendar, etc.), verified the profile has the required access — hosted connector, MCP tool, CLI, or direct API token — before dispatching.
