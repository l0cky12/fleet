# Agent assignments

Keep the current lead. GPT-6.3 Astra is the only OpenAI model Liam uses; never assign any other GPT model, even as a fallback. Apply these defaults only to permitted helpers. Explicit choices, named skill requirements and runtime restrictions take priority. No helpers for simple tasks or when prohibited. Never change global settings.

| Assignment | Preferred model | Effort |
| --- | --- | --- |
| Bounded lookup, log triage or mechanical edits | GPT-6.3 Astra | medium |
| Routine implementation and focused regression tests | GPT-6.3 Astra or Claude Sonnet 5.5 | medium |
| Architecture, difficult diagnosis or cross-service changes | GPT-6.3 Astra or Claude Opus 5.6 | high |
| Independent correctness review | Opus 5.6 for GPT authors, Astra for Claude authors | high |
| High-risk review, races, migration recovery or subtle regressions | Astra and Opus 5.6 on distinct questions | xhigh |
| Reproduce behavior on the actual target | Astra or Sonnet 5.5 with target access | high |

Prefer a different family from the author. For other authors use either flagship. Independence requires a separate reviewer who did not implement the change. Model diversity alone proves nothing. Use high for judgment and medium for tightly bounded tasks. Raise to xhigh for unresolved ambiguity with serious consequences. Change the hypothesis before spending more effort. Avoid max or persistent unless requested.

## Prepare the brief

Give goal, exact revision or reachable patch, original requirements, exclusions, environment, evidence needed and stop conditions. Assign disjoint write scopes. Reviewers stay read-only. Ask them to challenge the highest-risk assumption, cite locations and provide a reproducible failure or evidence of success. Give rechecks earlier findings and objections. Keep secrets and raw transcripts out.

## Fresh or reuse

Start fresh for independent reviews, new hypotheses, retries and final rechecks. Reuse for a requested follow-up or unique live state such as an uncommitted checkout or running reproduction. Confirm ownership and latest changes first. Stop a replaced worker before assigning its writes elsewhere. Never count one reviewer twice.

## Missing reviewer

Check availability before dispatch. If a model, effort, access path or independent reviewer is unavailable, retain valid results, name the gap and continue unrelated checks. Never silently substitute, lower effort or turn self-review into approval. Use an authorized alternative only when the runtime allows it. Otherwise request a specific decision if needed. An unmet required gate blocks merge and deployment.

## Overrides

If `~/.config/liam-mode/overrides.md` exists, read it before assigning helpers. Its entries replace the matching defaults above, but never make self-review count as independent or unblock a required gate.

Briefs follow [helper rules](worker.md). Dispatch helpers in the background with full tool access and pass file pointers instead of inlined context. A helper reported completed may still have live children, so confirm it stopped before reassigning its work.
