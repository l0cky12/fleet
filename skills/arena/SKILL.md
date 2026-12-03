---
name: arena
description: "Run two or three independent candidates on the same task, pick a base, and graft the best parts of the others into it."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/arena (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Use this when one attempt at a non-trivial artifact could lock in the wrong shape. It costs several agent runs, so run it only when the owner asks. It works in any agent harness. Use whatever that harness offers for running a helper, and fall back to the command line. Open a short checklist with one entry per phase (A Frame, B Fan out, C Judge, D Pick, E Graft, F Verify, G Report) before launching anything. Do the phases in order and finish each one before starting the next.

## Phase A: Frame

Every candidate gets the same brief, so the brief is the contract.

1. Name the artifact each candidate produces.
2. Write 3 to 6 gradeable checks for success on this task. Only you and the judge see them. Candidates see the task.
3. Use the [Locky model configuration](../locky-models.md) and the owner's override. Pick at least two seats from the configured runtimes the owner has set up. Repeat a runtime only when the work needs different drafts and the same model can produce them. Report any unavailable seat.
4. Give each candidate its own location: a git worktree, or `/tmp/arena-<slug>/candidate-<n>/` if that is not possible. See [keep their writes apart](../principle-separate-before-serializing-shared-state/SKILL.md). Candidates work on copies. None may deploy, delete data, or send anything outside the repo.

## Phase B: Fan out

1. Start every candidate at once, each with the brief, the shared grounding paths, its own location, and a request for the artifact plus a short rationale naming the alternatives it considered and rejected. Use the first way below that your harness supports for that seat:
   - A helper or subagent from your own harness, run in the background, if it can use the seat's model and effort and work in the candidate's location.
   - The seat's own command line, run in the background inside the candidate's location, with writes limited to that location. For example `codex exec`, `claude -p`, or `grok -p`.
   - If nothing can run in the background, run the candidates one after another in their separate locations and say that they were not parallel.
2. Wait until every candidate has finished. Do not poll in a loop. If one produces nothing, go on with the rest and note the dropout.

## Phase C: Judge

Start this only after Phase B is finished.

1. Choose the first available read-only judge allowed by the model configuration. If none can run, skip the judge and say so.
2. Give the judge the candidates by path, with model names hidden, and the Phase A checks. Ask for a score per candidate per check and a recommended base.

A timeout, error, empty reply or usage limit is not a verdict. Skipping the judge is allowed. Treating a failed judge as agreement is not.

## Phase D: Pick a base

1. Read every candidate end to end while the judge runs.
2. Score each against the checks one by one, not on overall feel.
3. Wait for the judge, then compare. Agreement confirms the pick. Disagreement means one of you is biased or a check was ambiguous. Read both rationales before deciding.
4. Pick the base the owner can run and a later agent can extend most easily without breaking what already works. If two tie, take the smaller, cleaner one. See [smallest change](../principle-laziness-protocol/SKILL.md).

## Phase E: Graft

1. Walk each losing candidate once more for what is worth porting into the base, usually one or two things each.
2. Fold each in by hand so the result still has one design. See [fit it into one design](../principle-redesign-from-first-principles/SKILL.md). Do not paste mechanically.
3. If the candidates converge on one shape, that is strong agreement. Ship it and note it. If they diverge wildly, the brief was under-specified. Reframe and rerun Phase A instead of averaging.

## Phase F: Verify

1. Check the combined result the way the owner will use it. See [check the real result](../principle-prove-it-works/SKILL.md).
2. If that finds a problem the arena missed, either the brief was wrong (return to Phase A) or a candidate caught it and you missed the graft (return to Phase E). Do not paper over it.

## Phase G: Report

Give one artifact, with a short note beside it: the base and why, the judge's verdict or that the judge was skipped, each graft and its source candidate, what you rejected and why, any convergence or dropouts, and the verification result. Link the artifact and the candidate locations.
