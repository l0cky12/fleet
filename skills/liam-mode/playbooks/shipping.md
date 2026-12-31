# Land verified PRs

Landing needs the owner's explicit authority. Confirm each landing before starting the next.

1. Capture the chain bottom to top: head and base branches and SHAs, destination repo and branch. Leave unrelated PRs alone. Inspect pending merge requests on entry and cancel any lacking the gates below.
2. Verify each PR independently. A reviewer who did not write the code runs the change as a user would, parent against head, and records PASS, PASS+NOTES or FAIL with head SHA, base SHA and patch-id of the diff. Green CI and bot approval are not verdicts.
3. Land only the contiguous verified run from the bottom. Stop at the first PR without a passing verdict.
4. Before trusting an older verdict, compare the patch-id at the verdict SHA with the current head. A rebase can move a PR without failing a check. A matching patch-id keeps a review only after confirming it applies to the new base. Changed behavior gets fresh checks.
5. Merge one PR at a time under a server-enforced head condition (for example `gh pr merge --match-head-commit <sha>`), confirming the destination first. Read the PR back: a merge queue can report success when it only queued. Fetch and confirm the merge commit is in the destination history. Arm auto-merge only when the verdict covers the current head and repository rules enforce required checks. Never use admin override or change protection.
6. Retarget the next PR to trunk, replay only its own commits onto the merge result and push with a lease on the captured SHA. Before any push or rebase, cancel pending merges for every affected PR and require confirmation.
7. Do not touch the stack while it lands. A stalled merge is diagnosed before anything changes.
8. Stop at the ceiling. Extending the run needs new verdicts.

Report the verified run, each verdict and who produced it, what landed and how you confirmed it, and any unresolved state.
