---
name: independent-second-model-review
description: "Use to confirm a deliverable with a second, different model."
version: 1.1.0
author: Hermes
license: MIT
metadata:
  hermes:
    tags: [orchestration, review, verification, second-opinion, claude, model-routing]
---

# Independent Second-Model Review

Use when the user says "use <model X> to confirm this is right" (e.g. "use claude opus to check the code"), or when a deliverable should be verified by a second, different model before merge/build/apply. The whole point is that the reviewer is **not** the model that built the code and **not** the orchestrator, so it is a genuine third-party opinion rather than a rubber stamp.

This complements the orchestrator's "evidence over claims / verify independently" rule by adding a *different-model* pass.

## Review evidence access — snapshot paths may be blocked by sandbox scope

The reviewer (Claude CLI, Codex) often runs in a sandboxed or non-Hermes process that may NOT have access to `/tmp/dft-r*`, `/tmp/dft-*publish.*`, or other orchestrator-created snapshot directories. The review prompt MUST include a fallback evidence path so the reviewer can inspect the code regardless of sandbox scope.

**Write every review prompt with BOTH access methods:**

1. Local snapshot path (works when the reviewer runs in the same process scope):
   `Post-fix copies of changed files: /tmp/dft-r<N>/`
2. Remote diff via `gh` (works regardless of sandbox — uses the API):
   `PR diff: gh pr diff <N> -R <owner>/<repo>`

Use this structure:
```
Evidence access: snapshot at /tmp/dft-r<N>/ (if reachable), or
run `gh pr diff <N> -R <owner>/<repo>` to fetch the latest diff.
```

**Pitfall — do NOT rely on file path access alone.** When the reviewer process has a different filesystem scope, it cannot stat `/tmp/dft-*` directories the orchestrator created. Symptoms: failed `ls`, `cat`, `stat`, `find` commands with permission-denied or ENOENT errors. The review prompt must always provide the `gh pr diff` alternative so the reviewer can fall back to the remote API without re-asking.

2. **Confirm the target model is real and reachable before dispatching.** Do not assume a slug. Discover available models:
   - `claude --help` shows the `--model` flag ("provide an alias like 'opus', or a full name like 'claude-opus-4-8'").
   - The CLI tooltip/warnings often name the currently available model (e.g. "Claude Fable 5 is currently unavailable. Please use Opus 4.8"). That is trustworthy signal that the slug is valid.
   - Check creds/config exist FIRST (`~/.claude.json`, `~/.claude/`, `~/.codex`) so you don't burn a dispatch on an auth failure.
2. **Dispatch the review CLI.** Two valid patterns:

   **Leaf subagent (default — use when isolation matters or the review is long):** Enclose the review in a dedicated subagent via `delegate_task`. The subagent's job is to run the CLI and return the **verbatim** model output + the real exit code — not to write its own summary of it. Pass it the working dir, the spec it should judge against, the exact file list, and the review rubric (correctness, safety, test adequacy, output schema, runtime caveats). Subagent isolation is safer when the review modifies state or runs complex multi-step logic.

   **Direct terminal dispatch (simpler — use for short review-only CLI calls that just return text):** Run the review CLI directly as a background terminal process. No subagent overhead, output captured to a file:
   ```bash
   terminal(command="cd <worktree> && claude -p --model opus \"$(cat /tmp/review-prompt.md)\" > /tmp/review-<pr>-r<N>.log 2>&1; echo EXIT:$?", background=true, notify=true, timeout=600)
   ```
   Read the output from the log file after notification. Verify exit code. Use this when the review prompt is self-contained, the review makes no file changes, and the subagent's task would be trivially "pass these args to the CLI and return its output" — the subagent adds no value.
3. **Force read-only.** The review must not modify files, run the build, run tests, or touch external services (e.g. no live Google). Pair `--permission-mode bypassPermissions` with a strict "do NOT modify/create/delete any files" instruction in the prompt.
4. **Anti-rubber-stamp.** Instruct the reviewer to flag genuinely wrong things and give PASS/PARTIAL/FAIL per area plus an OVERALL verdict. Do not accept "it looks fine" as the ideal outcome.
5. **Verify no files changed.** After the subagent returns, run `git status --short <dir>` — must be empty (matches committed state). A review that edits files has failed its contract.
6. **Treat findings as high-signal truth.** If a second model flags a real defect, route the fix back through the implementer (coding-agent CLI), not the orchestrator's own hands.
   - **Sequential pipeline (Codex → review → fix → re-review):** re-review after every fix round. The fix loop is capped at 3 rounds.
   - **Autonomous mode (user unavailable — the user stated they cannot answer questions or approve commands):** The autonomous scope extends BEYOND the fix loop to the entire pipeline. Praxis decides ALL decisions at every stage across every phase (build, review, fix, publish, next) — no questions, no approval requests, no clarifications. Make every decision with the best available information; document assumptions in the report or PR body, never in questions. Approval for every step is assumed from the initial explicit authorization. Specific autonomous decisions:\n     - Fix loop cap: 3 rounds. At cap, decide (route to merge, report done, reclassify blocked) — never ask.\n     - Usage exhaustion mid-pipeline: wait 2 hours, retry once; if still exhausted, retry every 30 minutes until usage returns. Do not stop, ask, or abort.\n     - Ambiguous defaults: use the recommended choice, state it in the summary, and proceed.\n     - Merge rights blocked: document the review-approved state and continue to the next task. Do not stop the pipeline for a merge permission you cannot obtain.\n     - Review disagreement (parallel mode): weigh evidence and domain authority yourself — do not ask the user to adjudicate.
   - **Parallel review (both reviewers at once):** apply all converged findings as a batch, re-run the verification gate, and deliver — do not re-review. The re-review catches nothing new because the second pass is the same model looking at downstream effects of its own suggestions.
7. **Report the honest verdict** — including caveats, not just a pass/fail headline. If it's "PASS WITH CAVEATS", say so and act on the caveats.

## Sequential review pipeline (Codex → review → fix → re-review → PR)

Use this when the user wants a single-feature PR built and reviewed sequentially — the most common pattern for feature development.

### Worktree isolation

The reviewer runs in a detached worktree from the PR branch, not in the live repo:

```bash
# After Codex pushes a PR branch to the fork:
git clone --reference /home/liam/dotfiles /tmp/dft-review<N>
cd /tmp/dft-review<N>
git fetch origin feature/<branch>
git checkout feature/<branch>
# Then dispatch the review from this worktree
```

`git clone --reference` shares object storage — zero copy, fast checkout. The worktree is writable, avoiding `index.lock` errors from read-only mounts.

### Three-dot diff pattern

The reviewer needs the diff of what actually changed, not the full file. Compute before dispatch:

```bash
cd <worktree>
git diff origin/main...HEAD > /tmp/dft-diff.txt
```

Include this diff in the review prompt so the reviewer sees only the changed lines, not the entire codebase. The three-dot form shows `main → HEAD` changes only, excluding what's already in main.

### Review prompt structure

The prompt structure that produced high-quality Opus reviews in this environment:

```markdown
You are reviewing a feature implementation. Here is the three-dot diff
against origin/main: <diff>

Review context:
- Target repo: <owner>/<repo>
- PR branch: <branch>
- Prior commits on this branch: <commit SHAs>
- Merge-base: <sha>

Acceptance criteria (what "done" means):
1. <criterion 1>
2. <criterion 2>

Checklist:
- Does the implementation satisfy every acceptance criterion?
- Are there defects (correctness, safety, edge cases, regression risk)?
- Does the code follow the repo's conventions (file layout, naming)?
- Are tests adequate? Do they assert behavior or just exit codes?
  Mutation-test one suspected-weak check: replace behavior with a wrong literal and
  confirm the test fails. Tests that grep for literal source strings the same commit
  introduces are tautological — they can only fail on reformatting.
- Are there scope leaks (changes beyond what the feature requires)?
- Are docs/registries updated (README, wiki, .gitignore)?
- **Neutrality guidance for parallel PR builds:** if another independent
  PR is adding a closely related feature (e.g. battery bar widget vs
  low-battery alerts, or a separate theme-targets PR), include explicit
  "do NOT flag" instructions: "A separate parallel PR will add [feature];
  do NOT flag its absence as a defect here. However, DO flag if this
  branch's design would structurally conflict with that PR."

Output format:
1. VERDICT line: PASS | CHANGES_REQUIRED | FAIL
2. Each defect as a numbered section with severity (major/minor):
   ## DEFECT N (severity) — one-line title
   file.py:line: mechanism description.
   FIX: concrete fix instruction.
   REPRODUCTION: read-only evidence (diff, test output).
3. NON-DEFECTS section: things that looked wrong but are actually fine.
4. TEST EVIDENCE: commands run, output, exit codes.
5. No files modified, no live services touched.
```

### Fix loop and re-review

1. After the review returns CHANGES_REQUIRED, **post the findings to the PR** by transforming the raw reviewer output into structured numbered defects (file:line + mechanism + concrete fix). Post via `gh pr review <N> --repo <owner>/<repo> --request-changes -b '<structured body>'` — this sets the official PR review state, unlike `gh pr comment` which only adds a note. Then route each defect to the implementer as concrete fix instructions.
2. The implementer commits and pushes fixes, then posts a structured comment on the PR with what changed, the commit SHA, and gate evidence.
3. **Update the review prompt before re-dispatching:** replace the old commit SHA list in the review prompt with the new fix commit(s) using `sed`, so the reviewer knows exactly what changed since the last pass:
   ```bash
   sed -i 's/commits 7a2001a, 9d1b5a8/commits 7a2001a, 9d1b5a8, and fix c5a0043/' /tmp/review-prompt.md
   ```
   Re-issuing the same unchanged prompt means the reviewer re-evaluates from scratch instead of checking which defects were fixed. The `sed` update tells it what changed and focuses the second pass on regressions.
4. **Read back the prompt file before dispatch.** After `sed`-updating the prompt, verify its branch name, commit SHAs, and PR number match the intended target — especially when managing multiple parallel reviews across different PRs. The most common error is editing one file path while the review process reads a different file (stale copy, wrong temp directory). A 5-second check prevents a wasted fix round:
   ```bash
   head -15 /tmp/review-prompt.md   # confirm branch/commit/PR metadata
   ```
5. **Include explicit acceptance criteria in every review prompt.** Findings are sharper and better-targeted when the reviewer has a concrete definition of "done" to check against. Write 3-5 criteria that match the feature's delivery contract:
   ```
   Acceptance criteria (what "done" means):
   1. Each optional app target renders its specified tokens (colors, theme name, slug reference).
   2. A write failure in any optional target does not abort the switch — state file still updates.
   3. --prefix previews report live deployment status, not preview-dir status.
   4. The slug "current" is reserved and cannot name a user theme.
   5. docs/themes.md, README, and .gitignore reflect the actual behavior, not aspirational behavior.
   ```

5b. **Carry forward prior-round accepted findings as established facts in re-review.** Before re-dispatch, the re-review prompt must open with the prior round's accepted findings that the fix addresses (the defect, its location, the implementer's fix commit and one-line change, and your verification of it). State these as already-resolved. Then tell the reviewer to check ONLY whether the fix is correct and whether anything regressed — not to re-verify the entire feature. This keeps re-reviews focused on the delta rather than starting from scratch each round.

   Proven pattern (after round 1 found a defect, round 2 opens with):
   ```markdown
   PREVIOUS ROUND found: defect X at file:line NNN — description of what was wrong.
   FIX APPLIED: commit abc123 — single-line description of what changed.
   VERIFIED: regression test 'test name' passes; structural assertion passes; diff-check clean.

   Your job for this round: confirm the fix is correct and nothing regressed.
   Do NOT re-verify previously accepted behavior unless a test suggests regression.
   ```

6. Each defect in the review must cite a concrete file:line from the diff and a concrete reproduction path (not just "possible issue" speculation). If the reviewer cannot reproduce, it should say "not reproduced" rather than calling it a defect.
7. **Cap: max 3 fix rounds. Praxis decides autonomously at cap — do not ask the user. If claude/codex usage tokens are exhausted mid-pipeline, wait 2 hours then retry; if still exhausted, retry every 30 minutes until usage returns.**

### Three-tier pipeline variant: Claude Code → Codex fix → Opus re-review (working-tree code)

For code that already exists **in the working tree** (no PR, no Codex build phase), the user's explicit preferred pipeline is:

1. **Claude Code round-1 review** — `claude -p --model opus --dangerously-skip-permissions < /tmp/review-prompt.md` against the live working-tree diff (`git diff`). The prompt must include the full acceptance criteria spec. Run read-only in the repo root as a background terminal process.
2. **Codex gpt-5.6-sol low fix** — Route all defects from round 1 to Codex as concrete fix instructions per defect (file:line, mechanism, exact fix). Two valid dispatch paths:

   **Preferred — direct `codex exec` (simpler, lower overhead):** Use when the repo is accessible from the Hermes host shell and you have `--sandbox danger-full-access`:
   ```bash
   write_file(path="/tmp/fix-<project>-r<N>.md", content="...")
   terminal(command="codex exec --skip-git-repo-check --sandbox danger-full-access -C <repo-path> \"$(cat /tmp/fix-<project>-r<N>.md)\"")
   ```
   The `-C <path>` flag targets the repo directly; `--skip-git-repo-check` bypasses the git-repo-exists guard; `danger-full-access` allows full file writes. This session proved it works cleanly against an uncommitted working tree (incompatible sandbox modes like `workspace-write` would fail with bubblewrap uid-map errors — use `danger-full-access`).

   **Fallback — `delegate_task` subagent (use when direct `codex exec` fails or isolation matters):** The subagent runs in a fully isolated context, useful when the Codex sandbox cannot reach the repo or when you want the fix to run independently of the current session's shell state. Pass the fix prompt as the subagent goal and pin the model explicitly.

   Name the fix prompt file with a versioned path matching the review round: `/tmp/fix-<project>-r<N>.md`. This prevents the concurrent-read race when multiple rounds are in flight (same pattern as versioned review prompt paths).

   Each fix prompt must include a scope guard: "DO NOT: reformat unrelated files, rename variables outside the fix scope, add new features, or rewrite the test file. Keep changes minimal and targeted to the listed defects."
3. **Claude Opus round-2 re-review** — Re-dispatch Claude Opus with an updated prompt that carries forward accepted findings from round 1 as established facts, and instructs the reviewer to check ONLY whether the round-1 defects are fixed and whether anything regressed.

**Cap:** Up to 3 fix rounds. Praxis decides autonomously at the cap — never ask.

**Key differences from the PR-branch pipeline:**
- No worktree isolation needed — the repo stays in place
- Review prompt uses `git diff` (working tree vs HEAD), not three-dot diff against origin/main
- Fixes are applied via direct `codex exec -C <repo> --skip-git-repo-check --sandbox danger-full-access` (preferred), `delegate_task` subagent (when isolation matters), or targeted `patch` calls (for single-edit fixes)
- No PR comments, no `gh pr review`, no commit-and-push cycle until the final deploy step
- After all rounds pass, deploy the clean working tree to the target host

**Prompt structure for working-tree reviews (no PR):** Include `git diff` inline or reference the file paths and instruct the reviewer to read them directly. The acceptance criteria section should be written from the feature spec, not from a PR body.

### Opus daily session limit — deferral and batching

Claude Opus (via OpenRouter/Anthropic) has a daily session quota that resets at a fixed UTC time, typically 6 hours after the first call in the UTC day. On this host the reset is observed at ~8:40pm UTC. A review that hits the limit mid-round returns `You've hit your session limit · resets <HH:MM> (UTC)`.

When this happens:

1. **Do NOT retry immediately** — the limit persists until the reset time advertised in the error message.
2. **Record the pending review:** round number, prompt file path (or its content), the target PR/branch/commit, and **any partial output already captured** (the reviewer may have returned useful findings before the limit hit). **Distinguish mid-verdict from pre-verdict limits:** if the session limit fired BEFORE the reviewer produced any findings (empty output, just the limit error), treat it as a clean deferral — no accepted findings to carry. If the reviewer produced SOME findings before the limit (partial STRUCTURED verdict with numbered defects visible), those findings are accepted evidence and should be routed to the builder immediately rather than deferred. State clearly in the deferred batch prompt which findings were already acted on so the reviewer doesn't re-find them.
3. **Defer all pending reviews to one batch after reset.** After the reset window opens, dispatch ALL queued reviews sequentially — Opus serializes per-session, and parallel dispatches race on the same token bucket. Start with the earliest-queued review first. On this host, a single batch of 3 reviews completes within the session budget.
4. **Update prompt content between attempts.** If the target branch gained commits while waiting (e.g., a parallel PR merged or the builder pushed a new fix round), refresh the prompt's commit SHAs and diff before re-dispatching — stale refs produce confused reviews.

### Cron-based deferred resume (alternative to in-process sleep)

When the limit hits and the session is better off released (the user said "wait N minutes and continue", or other work needs dispatching), defer via cron instead of blocking on in-process `sleep`:

```python
cronjob_manage(
  action='create',
  schedule='now+<minutes>',
  command='<command to resume pipeline>',
  description='Resume deferred reviews after Opus session limit reset'
)
```

This frees the current turn immediately. Use it when:
- The user explicitly asked for a timed pause ("wait 2h20m and keep going").
- There is other work to dispatch while the timer runs.
- The pipeline spans multiple models with shared reset windows.

**Combined Codex usage + Opus session limit scenario:** When both Codex (usage exhaustion) and Opus (session limit) hit simultaneously — as they do on this host at ~8:30-8:40pm UTC — coordinate both into one resumed pipeline:

1. Determine the later reset time from all error messages (Codex usage `resets <HH:MM>` and Opus session `resets <HH:MM>`).
2. Chain deferred Codex builds into one background job with `notify=true`:
   `sleep <seconds-until-reset>; codex exec ...; codex exec ...`
3. Batch all deferred Opus reviews into a single session after the same reset.
4. After the background job completes, **verify each worktree independently** before assuming it produced output — a usage-limit-adjacent run may have cut off mid-write (check expected files exist, `git status` is clean, structural assertions pass).

## Parallel reviewers: Codex + Claude Code simultaneously

For high-consequence work (production scripts, security-sensitive changes), run **two independent reviewers in parallel** — one from each model family — and accept only the **converged** findings:

1. **Dispatch both reviewers as separate leaf subagents in a single `delegate_task` call.** Each subagent drives one CLI:

   - **Codex reviewer:** `codex exec --skip-git-repo-check --sandbox danger-full-access -C <repo> -c model_max_turns=30 "<review prompt>"` (Codex is generally weaker at pure review; use for catching obvious defects, syntax errors, and missing edge cases)
   - **Claude CLI reviewer:** `claude -p --model claude-opus-4-8 --output-format text --permission-mode bypassPermissions "<review prompt>"` (stronger at correctness, safety, logic)

2. **Use the same review prompt for both.** The prompt must name the exact files, the spec they should be judged against, and the rubric. Keep it under 400 chars (Claude `-p` chokes on long prompts). If more detail is needed, write a spec file and reference it by path.

3. **Convergence-based acceptance.** When both reviewers flag the same issue, that issue is **confirmed** — fix it without further debate. When only one flags an issue:
   - If the stronger reviewer (Claude Opus) flagged it, treat it as probable.
   - If only the weaker reviewer (Codex) flagged it, evaluate it yourself — it may be a false positive.
   - When reviewers disagree on the same finding (e.g., one says "PASS", the other says "FAIL"), treat it as unresolved and route a targeted clarification to the stronger reviewer.

4. **Apply all converged findings as a batch.** After both reviews return, apply the fixes as targeted patches (not a full rewrite). Then re-run the verification gate once.

5. **Do not re-review after fix.** Apply the converged findings, pass the gate, and deliver. A re-review adds latency and rarely catches anything new — the second pass is the same model looking at downstream effects of its own suggestions.

### When to use parallel reviewers

| Situation | Use parallel? |
|---|---|
| Production script, security-sensitive, or destructive | YES — safety trumps token cost |
| Internal tool, read-only diagnostic, or docs | NO — single reviewer is sufficient |
| Filesystem changes, service restarts, config writes | YES — two models catch different failure modes |
| User explicitly asked for "codex then claude to verify" | YES — honor the user's workflow preference |
| Low-risk, well-understood automation | NO — single reviewer, or skip review entirely |

## Headless CLI command shapes

Claude Code (`claude`):
```bash
export HOME=/home/<user>          # sandboxed HOME hides ~/.claude creds
cd <repo>
claude -p --model <slug> --output-format text --permission-mode bypassPermissions "<review prompt>"
```

For multi-line review prompts, pipe from a file instead of inline `-p` — this avoids shell quoting truncation and long-argument limitations:
```bash
claude -p --model <slug> --dangerously-skip-permissions < /tmp/review-prompt.md
```

Some Claude CLI versions accept `--permission-mode bypassPermissions` and others expect `--dangerously-skip-permissions`. Both achieve the same effect. Try `--dangerously-skip-permissions` first; if the flag fails, fall back to `--permission-mode bypassPermissions`.

Capture stdout verbatim + `$?`. If a specific slug is rejected, retry once with the alias ('opus').

Codex (`codex exec`) when used for the implement side:
```
export CODEX_HOME=/home/<user>/.codex   # required; sandboxed HOME breaks auth
codex exec --skip-git-repo-check --sandbox danger-full-access -C <repo> "<prompt>"
```
- **No `--max-turns` flag** on codex exec (it is an invalid CLI arg in 0.146.x). Use the config override `-c model_max_turns=N`, or resume with `codex exec resume --last`.

## Pitfalls

- **Different model does NOT mean the answer is truth** — it's still a self-report. Verify the beyond-the-words claims yourself: no files changed (`git status`), exit code 0, output actually captured.
- **Model slug is not always what the user named.** Map the user's loose name to a real slug you've confirmed from the CLI; report the slug you actually used.
- **Do not write the code fix for a review finding yourself** — route it to the implementation channel and re-verify.
  **Exception — all concrete fixes at cap:** When round 3 (the autonomous max-rounds cap) is reached and every remaining finding has a concrete fix prescribed by the reviewer at file:line level with exact replacement text (or is trivially inferable from context with no design judgment required), Praxis MAY apply ALL of the remaining fixes directly — not just one. The criterion is specificity, not count: each fix must be unambiguous, require no implementation judgment, and be mechanically verifiable (regression test, structural assertion, syntax check). After applying, verify (test suite + structural assertions + git diff --check) and dispatch ONE confirm-only review round. If even one finding leaves ambiguity, spans multiple files with design implications, or requires implementation judgment, route that one to the builder as usual — but apply the unambiguous subset first to minimize the builder's scope.
- **One reviewer at a time.** Two agents/review runs on the same files can race and clobber each other. If you dispatched a redundant run, kill the late one and re-verify the surviving state.
- **Check for sibling/duplicate copies of every changed file.** Repos sometimes have the same logical file at multiple paths (e.g. `noctalia/.../Annotate.qml` AND `noctalia/.../overlays/Annotate.qml` as divergent copies). A fix that touches one copy is silently incomplete — the other copy retains the vulnerability, dead import, or stale behavior. Before finalizing a verdict, search the repo for every path matching the changed filename and verify all copies are consistent. When multiple copies exist, note which is canonical (determined by which Main.qml instantiates or the README's canonical tree listing) and flag the discrepancy even if the non-canonical copy is stale/dead.
- **Claude Code OAuth sessions expire periodically, blocking headless review dispatch.**
  `claude -p` fails with `Failed to authenticate: OAuth session expired and could not be refreshed`
  because the stored refresh token is stale. **Retry once before escalating** — a single retry of the
  same command sometimes succeeds when the stored token auto-refreshes on second attempt. Only fall
  through to the interactive setup-token flow after two sequential failures.
  Recovery (if retry doesn't work): requires an interactive browser flow — the agent cannot
  re-authenticate silently. Run `claude setup-token` in a background PTY session, extract the
  authorization URL from the output preview, and ask the user to open it, approve, and paste the
  returned code. Feed the code into the PTY session via `process(action="write")`. After re-auth,
  subsequent `claude -p` calls succeed for the session lifetime. If the user is unavailable for
  re-auth, route the review to a reachable alternate model (Codex via OpenRouter, etc.) instead
  of blocking the pipeline.
- **Prompt content drift across parallel reviews.** When managing multiple review prompts for different PRs, verify each prompt file's content immediately before dispatch. The most common failure: editing one file path while the review dispatcher reads a different file that still has stale content (wrong branch, wrong commits, wrong PR number). Read back the target file after writing, confirm its metadata matches the intended PR, then dispatch.
- **Versioned prompt-file paths prevent the concurrent-read race.** Do NOT overwrite the same prompt file path between review rounds. If round 1 writes `/tmp/review-pr<M>.md` and dispatches a background review, and you write round 2's prompt to that same path before round 1's process finishes reading, the in-flight process gets round 2's content with round 1's dispatch context — a wrong-PR review. Use versioned paths per attempt (`/tmp/review-pr<M>-r1.md`, `/tmp/review-pr<M>-r2.md`) so each dispatch reads a file no other writer touches.
- **Provenance gate before posting review approval.** Before claiming "APPROVED" (or passing the reviewer's verdict along), independently verify that the committed code is a strict subset of the code the reviewer actually examined. The reviewer certified a specific set of files and diffs (e.g. files in `/tmp/dft-r<N>/` or the `git diff origin/main...HEAD` they received in the prompt). If the committed version contains ANY additional hunks, changed files, or non-trivial whitespace the reviewer did not see, those are unreviewed changes — do NOT claim the review covers them. Compare the reviewer's certified snapshot against `git diff <commit>` or run a file-level diff between the snapshot directory and the committed tree. When the commit is a strict subset, report "APPROVED with condition" and state that the provenance gate confirms only reviewed content was published.
- **Tests that exercise the wrong layer.** A test that constructs a fake binary (e.g. a bash script that fakes `ffmpeg`) and runs it from bash asserts properties of bash, not of the code under test (e.g. QML plugins that call `spawn()` on the real binary). It passes identically against the vulnerable code because no plugin code is loaded, parsed, or executed. When reviewing a PR's tests, distinguish:
  - **Layer-under-test validation:** does the test actually call the code's public API, or does it construct a parallel toy that mimics an input/output contract?
  - **Regression guarantee:** would this test fail on the pre-fix vulnerable code? If not, it proves nothing about the fix. Require structural assertions against the changed source (grep for pattern absence in actual source files) as the minimum, and a real component/package harness as the ideal.
  If a test only exercises a replacement runtime (fake binary, mocked shell command) and never touches the code-under-test, flag it as insufficient. Require either a real harness that loads the component, or drop the behavioral claim and downgrade the validation claim to "source-structural assertions only."

- **Before chasing test failures after a tsconfig edit, verify `compilerOptions` structure.** When a compiler option (e.g. `tsBuildInfoFile`) is placed at the root of `tsconfig.json` instead of inside `compilerOptions`, `tsc` ignores ALL root-level options — `noEmit` is not honored, `target` silently defaults to ES5, and `tsc -b` silently emits `.js` files into the source tree. These compiled CommonJS artifacts then break ESM test runners (vitest, Jest with `type: module`) because the runtime resolves the `.js` file instead of the `.ts` source and throws `exports is not defined in ES module scope`. Symptoms: sudden spurious test failures or `Private identifiers...` or `hasOwn`/`replaceAll` TS errors in `node_modules/` that weren't there before — these come from the defaulted ES5 target, not from real code defects. Clean compiled artifacts with `find server -name '*.js' -o -name '*.js.map' -o -name '*.d.ts' | xargs rm -f`, fix the tsconfig structure, and re-run the gate.

## Support files

- `references/codex-claude-cli-notes.md` — session-verified flag/exit-code evidence for `claude -p` and `codex exec` on this host.
- `templates/review-prompt.md` — reusable review prompt template. Fill in the bracketed fields and tailor REVIEW QUESTIONS to the domain before dispatch.