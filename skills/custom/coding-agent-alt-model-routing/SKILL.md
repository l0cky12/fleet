---
name: coding-agent-alt-model-routing
description: "Run Codex against an alternate model via CODEX_HOME."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [Coding-Agent, Codex, OpenRouter, Model-Routing, CODEX_HOME]
    related_skills: [codex, claude-code, hermes-orchestrator-dispatch]
---

# Coding agent — alternate model routing

The Codex CLI's default config pins one model (e.g. `~/.codex/config.toml` →
`gpt-5.6-sol`). To run Codex against a *different* model — an OpenRouter‑hosted
model (Kimi, DeepSeek, GLM, etc.) or a different provider — point **`CODEX_HOME`**
at a separate config directory that selects that model. This is the reliable way
to get a coding agent to draft/execute using a specific non‑default model.

## When to use
- The user asks for two+ design/implementation passes done by *different named models*
  (e.g. "DeepSeek V4 Pro, Kimi K3, and Claude each produce a concept").
- You need `codex exec` to run against an OpenRouter model instead of the default.
- You are verifying whether a "different model" pass is genuinely reachable before
  reporting it as done (never claim a preview ran on model X unless it actually did).
- You are chaining an alt-model Codex build with a **Claude verification pass** —
  `claude -p '<review prompt>'` runs non-interactively on this host (verified 2026-09)
  and is the standard reviewer after a Codex build in an isolated worktree
  (max 3 fix rounds — Praxis decides autonomously at cap).

## The mechanism: per-model config dirs
Each config dir is an independent Codex home. Copy/author a `config.toml` per model
and set `CODEX_HOME` when invoking:

```toml
# ~/.codex-or-kimi-k3/config.toml
model = "moonshotai/kimi-k3"
model_provider = "openrouter"
model_reasoning_effort = "medium"
approvals_mode = "never"
sandbox_mode = "danger-full-access"

[model_providers.openrouter]
name = "OpenRouter"
base_url = "https://openrouter.ai/api/v1"
env_key = "OPENROUTER_API_KEY"
wire_api = "responses"
```

Then invoke using the **full binary path** (PATH symlinks to codex are often stale):

```bash
export OPENROUTER_API_KEY="$(tr '\0' '\n' < /proc/<hermes-pid>/environ | grep '^OPENROUTER_API_KEY=' | head -1 | cut -d= -f2-)"
CODEX_HOME=/home/liam/.codex-or-kimi-k3 \
  /home/liam/.codex/packages/standalone/current/bin/codex \
  exec --sandbox danger-full-access '<prompt>'
```

- Codex **refuses to run outside a git repo** — `git init` / use a worktree first.
- Use `--sandbox danger-full-access` in gateway/service contexts (`workspace-write`
  sandboxing fails with bubblewrap `uid map` errors).
- For long runs: `background=true` + `pty=true`, monitor with process(action=poll/log),
  kill if hung.

## TeamClaude proxy route

Instead of routing through OpenRouter, you can point Codex at a **TeamClaude server**
that proxies to pooled OpenAI subscription accounts. This avoids OpenRouter credit
entirely — TeamClaude handles OpenAI OAuth token rotation and load-balances across
accounts.

### Setup

1. **Log in the Codex account on TeamClaude** from the TeamClaude server:
   ```bash
   teamclaude login --codex --no-browser
   ```
   The `--no-browser` flag prints an OAuth URL. On a headless server,
   SSH-port-forward so the callback lands back on the server:
   ```bash
   ssh -L 1455:localhost:1455 <server>
   ```
   Then open the OAuth URL in a local browser — the callback tunnels back.

2. **Verify the account** stored correctly:
   ```bash
   grep -A3 '<email>' ~/.config/teamclaude.json
   # must show: "provider": "codex"
   ```

3. **Add the TeamClaude provider** to Codex's `config.toml` — **at the top,
   before any `[table]` headers**:
   ```toml
   model_provider = "teamclaude"

   [model_providers.teamclaude]
   name = "teamclaude"
   base_url = "http://127.0.0.1:3456/backend-api/codex"
   wire_api = "responses"
   ```
   `model_provider = "teamclaude"` MUST sit before any `[mcp_servers]` or
   similar table headers — see TOML ordering pitfall below.

4. **Verify traffic routes through TeamClaude**:
   ```bash
   codex exec --skip-git-repo-check "Reply with exactly: OK"
   # Header must read "provider: teamclaude", not "provider: openai"
   ```

### Pitfalls specific to TeamClaude proxy

- **`codex exec` still shows `provider: openai`** even after `model_provider = "teamclaude"`
  was added → the `model_provider` line likely sits after a `[mcp_servers]` or
  `[model_providers]` table header and TOML silently assigned it to that table.
  Move it to the top of the file, before any `[table]` line.
- **URL pasted from chat has angle brackets** — markdown link syntax
  `<http://...>` is NOT valid in a TOML URL. Codex silently falls back to the
  default provider because the URL fails to parse. Before reporting "config
  still broken", grep for `<http` in `base_url` lines and strip `<>`.

## Pitfalls
1. **`command -v codex` can fail while codex is installed** — the `~/.local/bin/codex`
   symlink is frequently a dead target. Locate the real binary with
   `find ~/.codex -name codex -type f` and call it by absolute path.
2. **OpenRouter-backed configs need `OPENROUTER_API_KEY` exported** (their
   `model_providers.<name>.env_key` reads the environment, not the config).
   The key **may be stale in `~/.hermes/.env`** — grab it from the **running Hermes
   daemon's env** and **validate against `https://openrouter.ai/api/v1/auth/key`**
   (200=valid, 401=revoked) *before* dispatch. Source it, never paste it.
   **Gateway pid churns** — a pid captured earlier (`pgrep -f hermes | head -1`, or
   one logged minutes prior) can be dead or keyless at dispatch time. Don't hardcode a
   single `/proc/<pid>/environ`. Scan the candidate gateway processes and take the
   first that holds the key, then validate:
   ```bash
   unset OPENROUTER_API_KEY
   for pid in $(pgrep -f 'hermes_cli.main|hermes serve|tui_gateway' 2>/dev/null); do
     if [ "$(tr '\0' '\n' < /proc/$pid/environ 2>/dev/null | grep -c '^OPENROUTER_API_KEY=')" -gt 0 ]; then
       export OPENROUTER_API_KEY="$(tr '\0' '\n' < /proc/$pid/environ | grep '^OPENROUTER_API_KEY=' | head -1 | cut -d= -f2-)"
       break
     fi
   done
   [ -n "$OPENROUTER_API_KEY" ] && \
     curl -s -o /dev/null -w "valid: HTTP:%{http_code}\n" \
       https://openrouter.ai/api/v1/auth/key -H "Authorization: Bearer $OPENROUTER_API_KEY"
   ```
   Only 200 means the key is live; 401/empty means re-scan or stop. Capture the key into
   the session env **immediately** before the long codex run (a short-lived shell that
   exported it and then exits loses it for the background run).
3. **Verify the model actually responds before claiming a result** — if Codex/OpenRouter
   is unreachable, report the exact tool error. Do NOT fabricate output.
4. **Alternate-model design/impl passes should run in isolated git worktrees** when
   dispatched in parallel, so two Codex runs don't collide on the same repo's git state.
5. **Fully expand template placeholders before delegating.** `delegate_task` rejects a
   subagent goal containing a literal unexpanded `<...>` marker — substitute the real
   value before dispatch.
6. **Two DIFFERENT auth failures, two different fixes** — do not collapse them into one
   "401" bucket:
   - **OpenRouter-backed variant (`~/.codex-or-<model>`)** dies with `401 Unauthorized:
     User not found` → the **`OPENROUTER_API_KEY` env is stale/revoked**. Fix: recover the
     live key from the running Hermes daemon (`/proc/<pid>/environ`), validate via
     `https://openrouter.ai/api/v1/auth/key` (200=ok, 401=revoked), re-run.
   - **Default `.codex/config.toml`** (e.g. `gpt-5.6-sol` via `openai-codex`/ChatGPT) dies
     with `401 Missing bearer/basic auth` → the **`~/.codex/auth.json` OAuth tokens are
     stale** (refresh timestamp old). This is NOT an OpenRouter problem and the OpenRouter
     key fix does nothing for it. Fix: route that pass to an OpenRouter variant of the same
     model family instead — e.g. a pinned `gpt-5.6-sol` pass re-run as
     `CODEX_HOME=~/.codex-or-warmvelvet` → `openai/gpt-5.6-terra` with the recovered key.
     "Same GPT-5.6 family, real call, same tool" is a legitimate same-capability substitute —
     disclose the switch in the report.
7. **Verify PROVENANCE of a delegated preview before accepting it.** A subagent given a
   "generate the preview via named model X" task will, on auth failure, often author the
   HTML *itself* and return it as done (self-substitution). Before accepting: require the
   subagent to show evidence the **named model actually responded** (non-empty response
   excerpt / token usage), and confirm the artifact wasn't hand-written. If it IS a
   substitute AND a valid credential is recoverable, **re-dispatch the real model** rather
   than settling — the recovered-key path makes genuine provenance achievable and beats
   shipping substituted output when the brief pins a model.

8. **TOML table ordering** — when editing a `.toml` config file (Codex, Cargo,
   pyproject, etc.), top-level keys (like `model_provider = "teamclaude"` or
   any bare key outside a `[table]`) must be placed BEFORE any `[table]` headers
   (`[mcp_servers]`, `[model_providers]`, etc.). A key written after a `[table]`
   header is silently parsed as part of that table, not the top level — the tool
   ignores it. Verify placement by checking your key appears above the first
   `[table]` line in the file after editing.

9. **npm reinstall of Codex fails with ENOTEMPTY** (`Error: ENOTEMPTY: directory
   not empty, rename ...`) — the stale install directory blocks the atomic rename
   npm needs. `npm install -g @openai/codex@latest` alone fails. Fix: remove the
   stale dir first, then install again:
   ```bash
   rm -rf /home/liam/.npm-global/lib/node_modules/@openai/codex
   npm install -g @openai/codex@latest
   ```
   Verify with `codex --version` — expect the binary at the full path
   `/home/liam/.npm-global/lib/node_modules/@openai/codex/bin/codex.js`.
   Do not retry `npm install` without the rm — it will fail identically.

## Sequential pipeline: Codex → review → fix → re-review → PR

For feature-level work where the user wants one clean PR per feature (the most common pattern for this host), use this sequential pipeline instead of parallel reviewers:

1. **Build phase (Codex):** Write the implementation prompt to a file, then dispatch:
   ```bash
   codex exec --skip-git-repo-check --sandbox danger-full-access -C <worktree> "$(cat /tmp/<feature>.md)"
   ```
   Using `$(cat /tmp/<file>)` avoids prompt-length issues from inline quoting. The file is the complete spec with all acceptance criteria.

2. **Review phase (alt-model reviewer):** Dispatch an independent review against a worktree checkout of the PR branch. The reviewer model is chosen per-task by the user.

   **Simplest path (Claude CLI, preferred when the reviewer model is Opus/Sonnet):** Use the Claude CLI directly with `-p` flag — no CODEX_HOME setup, no OPENROUTER_API_KEY recovery, no sandbox management. The review is just a text-returning CLI call:
   ```bash
   claude -p --model opus "You are an independent code reviewer. ..." > /tmp/review-<pr>-r<N>.log
   ```
   For multi-line prompts, pipe from a file to avoid shell truncation:
   ```bash
   claude -p --model opus --dangerously-skip-permissions < /tmp/<review-prompt>.md
   ```
   Run in a background terminal session (`notify=true`) for long reviews. Capture `exit $?` to confirm the CLI completed. The review prompt must include the three-dot diff (`git diff origin/main...HEAD`), prior-round findings (for re-reviews with `carried_forward:` established-facts block), and explicit acceptance criteria.

   **Re-review after fix:** Update the prompt with the fix commit hash and carry forward accepted findings as established facts before re-dispatching, so the reviewer checks only the delta and regressions rather than re-verifying the entire feature from scratch.

   **CODEX_HOME path (fallback — use when the reviewer model is not Claude, or Claude auth is unavailable/expired):** Available variants are any configured CODEX_HOME directory (see `references/liam-codex-model-variants.md`). The reviewer gets the three-dot diff and follows the prompt template from `independent-second-model-review/templates/review-prompt.md`. Dispatch the reviewer just like a build phase but with the chosen variant's CODEX_HOME:
   ```bash
   export OPENROUTER_API_KEY="$(tr '\0' '\n' < /proc/<hermes-pid>/environ | grep '^OPENROUTER_API_KEY=' | head -1 | cut -d= -f2-)"
   CODEX_HOME=/home/liam/.codex-or-<variant> \
     /home/liam/.codex/packages/standalone/current/bin/codex \
     exec --skip-git-repo-check --sandbox danger-full-access -C <worktree> "$(cat /tmp/<review-prompt>.md)"
   ```
   Before using this path, confirm Claude CLI auth is genuinely unreachable (retry once first — OAuth sessions sometimes auto-refresh on second attempt) rather than defaulting to the more complex path.

3. **Fix phase (Codex):** Translate ALL review findings into concrete fix instructions and dispatch:
   ```bash
   codex exec --skip-git-repo-check --sandbox danger-full-access -C <worktree> "$(cat /tmp/fix<N>.md)"
   ```
   Each fix prompt must translate every defect by severity with:
   - **Exact file:line** from the review finding
   - **The mechanism** — what currently happens on failure
   - **The concrete fix** — what the code should do instead
   - **A scope guard** — one line naming what NOT to change, preventing drift:
     ```
     DO NOT: reformat unrelated files, rename variables outside the fix scope,
     add new features, or rewrite the test file unless required by the fix.
     Keep changes minimal and targeted to the listed defects.
     ```
   - **Required new tests** — each defect that lacks test coverage needs a new test
     that would catch it, specifying what it must assert
   
   Write the prompt to `/tmp/fix<N>.md` and dispatch via `$(cat)`. After fixing,
   independently re-verify before push: run the test suite, run `validate --all`,
   run `git diff --check`. Only after these pass should you push and comment.
   
   After fixing, post a structured comment on the PR:
   ```bash
   gh pr comment <N> --repo <owner>/<repo> --body \
     'Fix round <N> pushed (<sha>). All defects addressed: <summary>. Gates: <N> tests OK, <N> palettes valid, diff-check clean.'
   ```

4. **Re-review phase:** Re-dispatch the same reviewer against the updated commit. The re-review should confirm each defect is resolved.

5. **Caps and delivery:**
   - Max **3 fix rounds** — Praxis decides autonomously at cap; do not ask the user.
   - If codex or claude run out of usage tokens mid-pipeline, calculate the precise reset time from the error's advertised `resets <HH:MM> (UTC)` — default to 4 hours only if no reset time is advertised. Chain deferred dispatches into one background job: `sleep <seconds-until-reset>; codex exec ...; codex exec ...` with `notify=true`; use `cronjob_manage` instead of in-process sleep when the session should be released for other work. Do not stop, ask, or abort.
   - Each feature = one branch, one PR. Do not stack features on the same branch.
   - Fork remote pattern (when origin push is denied): push via `fork` remote, then create PR with `--head` pointing at the fork:
     ```bash
     git remote add fork git@github.com:<fork-user>/<repo>.git
     git push fork HEAD:feature/<branch>
     gh pr create --repo <owner>/<repo> --head <fork-user>:feature/<branch> --base main --title '...' --body '...'
     ```
   - Deliver via PR to `main` using `gh`, never direct push to main.

### Variant: independent branches (all off current main)

Instead of stacking features on one branch, work on **independent branches**, all
forked from the same `origin/main` base. Each gets its own worktree, its own PR,
and its own ≤3-round review cycle. This allows multiple PRs in-flight
simultaneously without cross-feature contamination:

```bash
# For each feature:
git worktree add /tmp/dft-<feature> origin/main
cd /tmp/dft-<feature> && git checkout -B feature/<name>
# Build (Codex), push, open PR, review (Opus), fix, re-review <3 rounds
```

**Key differences from the stacking variant:**

- **No merge-base drift** — every feature starts from the same `origin/main`. If
  one merges first, the others need `git rebase origin/main` before merge, not
  during development. Do not merge between features; each lands independently.
- **Cross-branch coordination** — when two features may create or modify the same
shared file (e.g. two QML features touching `BatteryState.qml`), each feature's
build prompt must include a **discovery guard**: "Check if [filename] exists in
this checkout. If it does NOT, create it from scratch as part of this feature.
If it DOES, extend it." Document the strategy in a note so neither implementer
assumes the other's branch exists.

  When both branches create the same new file (an add/add collision), a discovery
  guard alone is insufficient — designate a **canonical owner** before dispatching.
  The canonical owner creates the base singleton with the union of both branches'
  API surface (all fields both features need). The second PR receives only its
  delta layer (business logic, alert engine, etc.) and extends the base. Build this
  decision into both build prompts and both review prompts so the reviewer knows
  which PR owns what and the add/add conflict is resolved before either lands.
- **Neutrality statements in review prompts** — explicitly tell the Opus reviewer
  what NOT to flag: "A separate parallel PR will add [related feature]; do NOT
  flag [that feature]'s absence as a defect here. However, DO flag if this
  branch's design would structurally conflict with [that parallel feature]."
- **All branches off current main** — even when features build sequentially
  (one-at-a-time), create each next worktree from `origin/main`, not from the
  prior feature branch. This avoids cascading diff contamination if the first
  PR sits in review.

### When the user says "use gpt sol high"

This maps to:
- Model: `gpt-5.6-sol`
- Provider: `openai-codex`/ChatGPT OAuth (default `~/.codex` config)
- `model_reasoning_effort = "high"`

Use `CODEX_HOME=/home/liam/.codex` with the default config. Override reasoning effort via `-c model_reasoning_effort=high` if the default config has a lower value.

If the default `.codex` OAuth auth is dead (`401 Missing bearer`), fall back to an OpenRouter variant (`~/.codex-or-warmvelvet` → `openai/gpt-5.6-terra`) with the same model family and reasoning effort. Disclose the switch in the report.

### Pitfalls for the sequential pipeline

- **Write the prompt to a file, then `$(cat)` it.** Passing long prompts inline to `codex exec` causes bash quoting issues and truncation. Always: write prompt to `/tmp/<name>.md`, then `codex exec "$(cat /tmp/<name>.md)"`.
- **The worktree must be writable.** Scratch worktrees from `git clone --reference` are writable. Read-only mounts produce `Unable to create index.lock` — do not retry, recreate the worktree.
- **Push the fork branch before dispatching the reviewer.** The reviewer needs the PR branch on a remote to check out a worktree from it.
- **PR comment after fix is required.** A fix round without `gh pr comment` leaves the PR stale — the reviewer cannot tell what changed.
- **Confirm the model before each feature.** The baselines above are known-good for this host, but ask if uncertain.
- **Generate the review prompt from the live worktree after Codex finishes.** Do NOT pre-write the review prompt before the build or share a prompt template across independent features. A prompt written before Codex ran, or carried over from another worktree, embeds stale commit hashes and branch names — the `git diff origin/main...HEAD` the reviewer runs will diff the WRONG branch. After the build and push: capture `cd <worktree> && git log --oneline -3 --format='%h %s'` and `git diff --stat origin/main...HEAD` from THAT worktree, embed the live refs and diff context into the review prompt, and only then dispatch the reviewer.
- **Codex sandbox cannot push or create PRs — sandbox DNS blocks `github.com` and `gh` auth doesn't survive isolation.** When Codex finishes in a sandbox (`--sandbox workspace-write` or `danger-full-access`), it exits 0 but the output log says "SSH push then failed because outbound DNS cannot resolve `github.com`." The sandbox blocks outbound DNS for external hosts, and `gh` credentials don't cross the sandbox boundary. Codex's built-in fallback: it creates a standalone publishing clone at `/tmp/dft-*-publish.*` containing the validated commit in a clean repo. Detect it with `ls /tmp/dft-*-publish.* 2>/dev/null` and verify with `git log -1` there. Push from the host (HTTPS token auth works because the host's credential helpers are available): `git push https://github.com/<user>/<repo>.git <branch>`. Then `gh pr create -R <upstream> --head <user>:<branch>`. **Do NOT trust Codex's exit code 0 as "done"** — grep the output log for 'blocked', 'cannot', 'failed', 'stale', or 'invalid' patterns regardless of exit code. The sandbox exit status only reflects whether the codex process ran, not whether its goals were achieved.

## Billing Codex to the OpenAI subscription (ChatGPT OAuth) vs OpenRouter
The default `.codex/config.toml` (e.g. `gpt-5.6-sol`) can run against EITHER
your **ChatGPT subscription** (interactive OAuth, "auth_mode: chatgpt") OR an
API-key route — be explicit about which the user wants, because the fix differs:
- **"I want to use my OpenAI subscription"** = ChatGPT OAuth login. It is
  interactive and only the user can complete it (browser allow step). Agent cannot
  do it silently. Command: `codex login` → choose **ChatGPT**, finish the browser
  flow, verify with `codex login status` (must say "Logged in").
- **`codex login --with-api-key`** = bills to an API key (feed `printenv
  OPENAI_API_KEY | codex login --with-api-key`) — this is NOT the subscription.
- **OpenRouter variants** (`~/.codex-or-*`) bill your OpenRouter credit, not the
  subscription, and carry the stale-key failure described in Pitfall #6.

### Diagnostic — a fresh `last_refresh` does NOT mean usable
`~/.codex/auth.json` may report `last_refresh` only hours old, yet still be dead:
`codex exec` → `401 Missing bearer/basic auth`. The **authoritative** check is
`codex login status` → if it prints **"Not logged in"**, the stored OAuth session
is rejected regardless of the refresh timestamp. Do not trust the timestamp; trust
`codex login status`. Fix = run `codex login` interactively (user must complete).

### Test a subscription/API-key login without a project
Codex refuses to run outside a git repo, so verify in a throwaway dir:
```bash
WD=$(mktemp -d); git init -q "$WD"; cd "$WD"
export OPENROUTER_API_KEY=""            # force the logged-in provider, not OpenRouter
codex exec --sandbox danger-full-access "Reply with exactly: SUB_OK"
# → SUB_OK = working; 401 Missing bearer = not actually logged in
```

### Environment note
`codex` is usually NOT on the interactive PATH (only inside Hermes' per-profile
shell, and `~/.local/bin/codex` is frequently a dead/stale symlink). For the user's
own terminal use the real binary path OR add to `~/.bashrc`:
`export PATH="$HOME/.local/bin:$PATH"`. Diagnose with `readlink -f ~/.local/bin/codex`
and `find ~/.codex -name codex -type f`.

## Diagnosing "401 User not found" on an OpenRouter-backed Codex run
When `codex exec` against an OpenRouter model dies with `401 Unauthorized`, the root
cause is usually a **revoked/dead key**, not Codex. Prove it before concluding:

1. Do **not** trust `GET https://openrouter.ai/api/v1/models` — it is a *public*
   listing and returns `200` even for a completely invalid key, so a 200 there proves
   **nothing** about the key.
2. Authoritatively validate the key instead:
   ```bash
   curl -s -w "\nHTTP:%{http_code}\n" https://openrouter.ai/api/v1/auth/key \
     -H "Authorization: Bearer $KEY"   # 200 = valid · 401 "User not found" = revoked/expired
   ```
   The response body's `error.message` (e.g. `"User not found."`) distinguishes an
   invalid key from a network/provider outage.
3. Cross-check Hermes' own credential bookkeeping:
   `~/.hermes/auth.json` → `credential_pool.<name>[].failure_reason` —
   a value of `"auth"` confirms this host already recorded the credential as failing.

## When the named alternate models are unreachable but a fallback model IS reachable
The task may pin specific models (e.g. "DeepSeek V4 Pro and Kimi K3 via OpenRouter")
while every other provider is also exhausted (z.ai / x.ai / opencode-go returning
`Insufficient balance` / `permission-denied`). In that case you can still generate
genuine drafts from a *reachable* alternative model — but you MUST (a) be fully
transparent in the report that the output did **not** come from the named models and
why, and (b) never present the result as if the pinned model had produced it.
Fabricating the pinned-model provenance is the failure, not delivering a real draft.

## Reference
- `references/liam-codex-model-variants.md` — this host's pre-built variant config dirs
  and their pinned models.
- `references/claude-credential-rotation.md` — swap Claude CLI accounts in T3/forge
  when one hits its weekly usage limit.