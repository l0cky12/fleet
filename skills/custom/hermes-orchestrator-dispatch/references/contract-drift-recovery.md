# Contract-Drift Recovery

Use when a specialist reply is syntactically complete but answers a different task, changes the requested inputs, or silently substitutes its objective.

## Acceptance check

Compare every revision with the original contract, not only the previous response:

- `task_id` and allowed status enum
- Objective, input paths/URLs, scope, and expected artifact
- Required evidence and response fields
- Prohibited-action and read-only boundaries

An unrelated but plausible response is still `revision-required`.

## Revision prompt pattern

Restate all of the following; do not assume retained context:

1. Task ID and original objective.
2. Exact scope, paths/URLs, and required evidence.
3. Required response structure and valid status values.
4. Explicit instruction not to introduce unrelated topics or do new work.
5. The prior valid findings, if the repair is format-only.

## Stop condition

Allow at most three revision attempts. If scope drift persists, mark the task failed and exclude it from final synthesis. Do not recycle unsupported or task-mismatched findings.