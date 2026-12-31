# Agent assignments

Keep the current lead. Apply these defaults only to permitted helpers. Explicit choices, named skill requirements and runtime restrictions take priority. No helpers for simple tasks or when prohibited. Never change global settings.

Model names come from the owner's settings, never from this file. Order of precedence: the task, then `~/.config/liam-mode/overrides.md`, then [personal settings](personal.md), then the roles below. When no setting names a model for a role, use the strongest model available to the session that fits it, and say which one ran.

| Assignment | Model | Effort |
| --- | --- | --- |
| Bounded lookup, log triage or mechanical edits | fast, cheap model | medium |
| Routine implementation and focused regression tests | mid-tier model | medium |
| Architecture, difficult diagnosis or cross-service changes | strongest model | high |
| Independent correctness review | strongest model from a different family than the author | high |
| High-risk review, races, migration recovery or subtle regressions | two strongest models from different families, on distinct questions | xhigh |
| Reproduce behavior on the actual target | mid-tier model with target access | high |

Prefer a different family from the author. If only one family is available, use a fresh session of the strongest model and say the family check did not run. Independence requires a separate reviewer who did not implement the change. Model diversity alone proves nothing. Use high for judgment and medium for tightly bounded tasks. Raise to xhigh for unresolved ambiguity with serious consequences. Change the hypothesis before spending more effort. Avoid max or persistent unless requested.

## Prepare the brief

Give goal, exact revision or reachable patch, original requirements, exclusions, environment, evidence needed and stop conditions. Assign disjoint write scopes. Reviewers stay read-only. Ask them to challenge the highest-risk assumption, cite locations and provide a reproducible failure or evidence of success. Give rechecks earlier findings and objections. Keep secrets and raw transcripts out.

## Fresh or reuse

Start fresh for independent reviews, new hypotheses, retries and final rechecks. Reuse for a requested follow-up or unique live state such as an uncommitted checkout or running reproduction. Confirm ownership and latest changes first. Stop a replaced worker before assigning its writes elsewhere. Never count one reviewer twice.

## Missing reviewer

Check availability before dispatch. If a model, effort, access path or independent reviewer is unavailable, retain valid results, name the gap and continue unrelated checks. Never silently substitute, lower effort or turn self-review into approval. Use an authorized alternative only when the runtime allows it. Otherwise request a specific decision if needed. An unmet required gate blocks merge and deployment.

## Overrides

If `~/.config/liam-mode/overrides.md` exists, read it before assigning helpers. Its entries replace the matching defaults above, but never make self-review count as independent or unblock a required gate.

Briefs follow [helper rules](worker.md). Dispatch helpers in the background with full tool access and pass file pointers instead of inlined context. A helper reported completed may still have live children, so confirm it stopped before reassigning its work.
