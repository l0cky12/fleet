---
name: council
description: Trigger this if the user says 'council'.
---

# Council

## Choose the review

| Task | Effort | Rounds |
| --- | --- | --- |
| Design | high | 1 |
| Routine review | high | Up to 2 |
| Security or major architecture | xhigh | Up to 5 |

Follow explicit instructions first. For a new design, show three quick mockups before review. Wait for a pick unless the direction is given or the choice delegated.

## Steps

1. **Prepare.** Address outstanding PR comments, fix known bugs and run relevant checks. Skip work being discarded.
2. **Convene.** Use named reviewers or the latest Claude Opus, GPT Sol and GPT Astra. Report unavailable members or unsupported effort without substitutions.
3. **Review in parallel.** Share the brief and evidence. Keep reviews read-only. For code or `council N`, request scores out of 10. N is the target, default 9. Flag redundant tests. Accept demonstrated narrow fixes or UI polish without permanent tests.
4. **Verify findings.** Wait for everyone before editing. Fix confirmed bugs and missed requirements. List deferred polish. Each fresh review counts as another round. Include the round in updates.
5. **Stop** at the cap, a finding repeated in consecutive rounds, or all reviewers meeting target with only minor findings. Missing scores and round limits never grant approval. Leave unmet gates pending.

## Run reviewers

In T3, resolve models with `orchestrator_capabilities`. Call `delegate_task` per member using the selected effort (`claudeAgent` → `effort`, `codex` → `reasoningEffort`).

Elsewhere use the native Opus tool and run once per Codex model:

```bash
codex exec -s read-only -m <model> -c model_reasoning_effort="<effort>" --ephemeral -C <repo> -o <reply-file> "<brief>"
```

## Report

Put a table of actual model IDs and scores by round in the PR description before the model credit, never a comment. Without a PR, use the final reply. Mark missing scores `no score`. Include the stop reason, unmet targets and deferred items.
