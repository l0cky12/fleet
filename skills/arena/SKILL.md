---
name: arena
description: "Run N parallel candidates at the same task, pick a base, and graft the strongest parts of the others into it. Use for 'arena this', 'throw it in the arena', or when one attempt at a non-trivial artifact would lock in the wrong shape."
---

# Arena

Several helpers attempt the same task. You pick the best result as the base and port the good parts of the rest into it.

Open a todo list with one entry per phase: Frame, Fan out, Cross-judge, Pick, Graft, Verify.

## Frame

Every candidate gets the same prompt, so the prompt is the contract.

1. State the artifact each candidate produces.
2. Write the rubric: 3 to 6 concrete, gradeable criteria for this task. Only you and the judge see it. Candidates see the task.
3. Pick the runners from [Dispatch](#dispatch). Use at least two, from different model families when possible. Add runners for several design directions. Repeat one model when the work is generation-bound and not judgment-sensitive.
4. Give each candidate its own git worktree, or its own scratch directory outside the repo when a worktree does not fit. Candidates never write to a shared path.

## Fan out

Send all dispatches in one message and run them in the background. Each helper gets the task, the path to the shared grounding, its own output path, and an instruction to return the artifact plus a short rationale. The rationale names the alternatives it considered and what it rejected.

If a candidate returns nothing, continue with N-1 and record the dropout.

## Cross-judge

When all candidates finish, dispatch one read-only judge from a different model family than yours. The judge scores each candidate by path label on every rubric criterion and recommends a base. Run the judge while you read the candidates. If no other family is available, say the family check did not run. Skip the judge only when no judge model is available, and say so.

## Pick

Read every candidate end to end. Score each one against the rubric, criterion by criterion. Compare your scores with the judge's. Agreement confirms the pick. Disagreement means someone is biased or the rubric was ambiguous, so read both rationales before you decide.

Pick the base a later maintainer can extend with the least risk to its invariants. When two tie, take the cleaner boundary or the smaller API.

## Graft

Read each losing candidate again for what is worth porting. Expect one or two items per candidate. Fold each in by hand so the result keeps one design. Do not paste mechanically. Read `principle-redesign-from-first-principles` when a graft changes the base's shape.

If the candidates converge on one shape, say so and ship it. No graft is needed. If they diverge wildly, the frame was under-specified. Rewrite the prompt and rerun instead of averaging them.

## Verify

Verify the merged artifact like any other output. Read `principle-prove-it-works` and check the real artifact. If verification finds a problem, either the frame was wrong, so reframe and rerun, or a candidate had it right and you missed the graft, so go back to Graft.

## Output

One merged artifact, and a short note that names the base and why, the judge's verdict or why none ran, each graft with its source, what you rejected, convergence or dropouts, and the verification result.

## Dispatch

Choose models in this order: the task, `~/.config/liam-mode/overrides.md`, `liam-mode/references/personal.md`, then the strongest models available from different families. Name the model each candidate ran on.

- T3 Code: use `delegate_task` for candidates on another provider or a separate checkout (`isolation: "worktree"`). Call `orchestrator_capabilities` once per thread first. Follow each delegate's returned `next` and never poll.
- Other runtimes: use the native subagent tool, in the background.
- No subagent tool: write the candidates one after another in separate worktrees yourself and say the arena ran serially. Serial runs share your blind spots, so mark the result lower confidence.
