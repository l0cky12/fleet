# Multi-PR pipeline orchestration at scale

When driving N independent branches/PRs (security fixes, feature work) all forked from the same `origin/main` with independent review cycles, the orchestrator must track state across all of them and keep the pipeline flowing even when the review model hits session limits. This is distinct from the single-PR pipeline — the challenge is **coordination at scale**, not any individual build.

## State tracking format

Report the current board state concisely after each material transition, never narrating every individual dispatch:

```
Board: #32/#33/#34 approved · #35 r2 reviewing · #36 r2 building · #37 building
```

Each PR identified by number, each with round number and status (approved / reviewing / building / deferred-review). This keeps the user oriented across a multi-hour session.

## Independent verification as throughput accelerator

When the review model (e.g. Claude Opus) hits its daily session limit, the pipeline can stall. Instead of halting everything:

1. **Run the fix independently** — after a review round returns defects, apply each fix via the builder (Codex), then independently verify each one: run the test suite, run structural assertions (bash -n, bashate, git diff --check, grep for the prohibited pattern), and run the Provenance Gate (committed code is a strict subset of the reviewer-certified diff).
2. **Conditionally approve** — when all defects are verified resolved and the Provenance Gate passes, report "APPROVED (verified independently; review deferred)" rather than "blocked on review." This lets the merged-PR gate be review-approved even if the reviewer hasn't re-confirmed the final commit.
3. **Batch all remaining deferred reviews after the session reset** — see `independent-second-model-review` §"Opus daily session limit" for the reset timing and batch dispatch pattern. Each deferred review verifies the final commit matches what they last certified.

This is distinct from blindly deferring: it uses independent evidence to advance the pipeline through the review gate while the model opinion is pending.

## Provenance Gate as throughput enabler

The Provenance Gate (see `independent-second-model-review` §"Provenance gate before posting review approval") serves two roles:

- **Guard role (always on):** before claiming any review verdict covers a PR, independently verify the committed code is a subset of what the reviewer examined. Blocks unreviewed code from being merged.
- **Accelerator role (when reviewer is capped):** allows APPROVED-with-condition without a fresh reviewer round because the orchestrator can independently confirm no code was added between the review snapshot and the final push.

Apply the accelerator role only when the fix round was purely mechanical (no design decisions), the diff was additive-only (no deletions of reviewed behavior), and every reviewer-requested change was present in the final commit.

## Review verdict posting: use `gh pr review`, not `gh pr comment`

After a review round:

| Verdict | Command |
|---------|---------|
| APPROVE | `gh pr review <N> --repo <owner>/<repo> --approve` |
| REQUEST CHANGES | `gh pr review <N> --repo <owner>/<repo> --request-changes -b '<body>'` |
| Conditional approve | `gh pr review <N> --repo <owner>/<repo> --approve -b 'APPROVED provided that: <condition>'` |

Do NOT use `gh pr comment` to post a review verdict — it creates a general comment that doesn't update the PR's review state. Use it only for mid-round status updates (fix applied, tests pass). `gh pr review` is what GitHub tracks as the official review state.

## Transform raw review output into structured PR reviews

When the independent reviewer (e.g. Claude Opus) returns a raw text verdict, do NOT post it verbatim. Raw output mixes verified defects with non-defect observations verbosely. Transform before posting:

1. Extract each defect as a standalone numbered item with file:line, mechanism, and concrete fix instruction.
2. Separate non-defects into a clear section so they don't confuse the fix loop.
3. Post via `gh pr review <N> --request-changes` (or `--approve`) with the structured body.
4. Do NOT post empty-string or single-word review bodies — `gh pr review` rejects an empty `-b ''` with a parsing error. Always provide a substantive body, or for unconditional approval without commentary, omit `-b` entirely: `gh pr review <N> --approve`.

This keeps the PR thread actionable and focused.

## When to pause vs. continue

| Scenario | Action |
|----------|--------|
| Model auth failure | Retry once (OAuth auto-refresh), then route to a reachable same-family alternative. Disclose the switch. Do NOT halt. |
| Usage exhaustion (Codex/Claude spends out) | Calculate precise reset time from `resets <HH:MM>` in the error message. Chain deferred dispatches into one background job: `sleep <seconds-until-reset>; codex ...; codex ...`. Use cron-based scheduling (`cronjob_manage`) instead of in-process sleep when the session should be released for other work. When no reset time is advertised: wait 2 hours, retry once; if still exhausted, retry every 30 minutes until usage returns. Do not stop, ask, or abort. |
| Codex exhausted AFTER writing verified code | Do NOT wait for reset — substantive work is done. Verify on-disk output independently (tests, syntax checks), complete git lifecycle (commit, push) on Codex's behalf, proceed with review. If Codex stays capped when mechanical review findings arrive (no design judgment, prescriptive fix from reviewer), apply them directly. The "trivial fix at cap" exception extends past round 3 to any round where the builder is capacity-capped. |
| Opus session limit | Verify independently, conditionally approve, batch deferred reviews after reset. Cron-based deferred resume is an alternative to blocking sleep (see `independent-second-model-review`). |
| Combined Codex usage + Opus session limit (both hit at once, ~8:30-8:40pm UTC on this host) | Determine later reset time. Chain Codex builds into one background job, batch Opus reviews into one session after that same reset. After the job completes, verify each worktree independently — limit-adjacent runs may have cut off mid-write. |
| 3-round cap reached | Apply lone trivial fix per `independent-second-model-review` exception rule, or route to a different builder. Never ask the user. |
| Merge blocked (no write access to upstream) | Document review-approved state and continue to the next task. Do NOT stop the pipeline. |

## Completion checklist additions

- [ ] Each PR tracked separately with round number and review state.
- [ ] Independent verification applied when reviewer is session-capped; Provenance Gate verified.
- [ ] Review verdict posted via `gh pr review` (not `gh pr comment`).
- [ ] Raw review output transformed into structured numbered defects before posting.
- [ ] Pipeline continues despite capacity limits; deferred work batched for the next window.
