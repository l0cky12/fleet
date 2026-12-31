# Autonomous, multi-phase and unattended work

Define done as a checkable predicate before the first iteration (tests green, repro fixed, all PRs merged, diff zero). Never relax it to declare victory.

1. Size the work and tell the owner. For a large program with several owners, publish the plan (phases, owners, one PR per change, and for each PR its unit, live and performance verification boxes) and wait for an explicit go. Skip the plan for one or two files. Settle open design questions by prototype, not by asking.
2. Choose a wake mechanism. An event to watch (CI, review, merge) gets a native event watch with a long heartbeat fallback. Otherwise use a fixed heartbeat sized to when a result is worth rechecking. If the session cannot wake itself after the turn ends, say so before starting, start no unattended work and request no merge that outlasts the turn.
3. Each iteration makes the smallest change the evidence justifies, verifies against the predicate, keeps it if it advanced and reverts what did not help. Verify each unit before the next.
4. Verification is independent of authorship. Nothing merges until reviewers who did not write the code have proven it, including a live lane that runs the change as a user would. No lane trusts a claim it has not checked.
5. Allow at most two fix-forward rounds per PR. Then report it blocked with the finding and evidence. Block only for a failing run at this head or a bug a user would hit. A problem the base already had gets one line.
6. Judge a stuck agent by side effects, not status text. Stop an abandoned agent and confirm it stopped before reassigning its work.
7. Never grant or bypass an approval the forge enforces. A disabled or soft-failed check is restored, not ignored. Loosening any gate needs proof and a fresh independent countersign.
8. Handle mid-run discoveries that serve the goal yourself, in their own PR when out of band. Surface only irreversible actions, real product calls and genuine dead ends.
9. Checkpoint each iteration in the decision trail. A plateau is not a stop: pivot the approach. Also pause when the owner says to. Pausing means finishing or backing out of the atomic step, committing a `wip:` checkpoint, creating no PR or push, and writing a resume note (intent, state, verified items, next step, key files, gotchas) that a cold-start agent can use.

Report the exit condition, iterations, what landed, what was discarded and the final predicate state.
