Default budget: about 60% of the combined lead and helper tokens for review, testing and runtime validation, and 40% for investigation and implementation. A planning target, not a quota. `~/.config/liam-mode/overrides.md` may change it.

# Validation

1. **Before coding**, map each requirement to an observable result, failure example and check. Pin the base, candidate and target. Identify which checks require special access. For read-only or no-test work respect limits and label missing evidence.
2. **Challenge the test.** Reproduce the original defect on the old version where safe. Confirm failure for the predicted reason and success on the candidate. For new features use a negative control. Include a boundary, cancellation, retry or regression relevant to the risk. Avoid irreversible tests on live data.
3. **Check the actual diff.** Include uncommitted work and generated changes. Verify consumers, error paths, data compatibility and recovery. Inspect weak assertions and mocks that bypass the changed behavior. Check relevant build, lint and test results including exit status and skipped tests.
4. **Audit helper work.** Compare each claim to the patch and raw evidence. Independently repeat the decisive check where permitted. Resolve disagreements with a reproducer. Track findings by ID, severity, disposition and remaining risk. Never count a summary as proof.
5. **Recheck the final candidate.** After changes invalidate affected evidence. Require fresh verdicts on the final head for required reviews. For high risk, split correctness and failure recovery across reviewers. Record who reviewed which revision, findings, scores if requested and missing verdicts. A timeout, green CI or round limit never satisfies an independent gate.
6. **Verify delivery.** For authorized releases follow the deployment and fleet playbooks. Distinguish tested locally, deployed and verified live. A passed review grants no permission to merge or deploy.

Report each material claim with the check, actual result and remaining gap. State whether required gates passed, failed or remain blocked. If measured usage is available separate implementation from validation across all agents, avoiding double-counting. Keep unclassified work separate. Never infer token percentages from elapsed time or agent counts.
