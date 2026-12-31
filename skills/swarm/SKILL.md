---
name: swarm
description: "Fan out N parallel helpers, wait for all of them, and return one report. Use for 'swarm this', or for parallel coverage, races, gauntlets and exploration."
---

# Swarm

Run N helpers at once and return one consolidated report. Use it when the work splits into independent slices or when several attempts at one brief should race. Do not use it for work one agent finishes in a few tool calls.

Open a todo list with one entry per phase: Frame, Fan out, Aggregate, Report.

## Frame

1. State the done predicate and the report the swarm must return.
2. Pick the shape. Partition into slices, race N helpers on one brief, or mix both. For a race, declare the rule before fan-out: `first pass`, `rank all` or `best-of`.
3. Pick each helper's model and effort from [Dispatch](#dispatch). For a model race, name each helper's model up front.
4. Give every writing helper its own worktree or output directory. Helpers that verify or measure name the exact commits. A measurement brief also names the method: sample count, what one sample is, and order. The helper records both in its result.

## Fan out

Send every dispatch in one message so the helpers start together. Run them in the background.

Every brief stands alone. Put the helper rules from `liam-mode/references/worker.md` first when that file exists, then the goal, the exact slice or race arm, how to verify, and what to report. A report starts with `PASS`, `ISSUES` or `BLOCKED` and carries evidence. A helper that can prove a defect lists every defect it can prove, not only the first.

If a helper drops out, continue with N-1 and record the gap.

## Aggregate

Read each finished result. Drop a result that omits the commits and method its brief names and rerun that helper once. After a second miss, record a gap. A gap is not a pass. For coverage, every slice needs a result. For a race, apply the rule declared in Frame. Do not paste raw helper output.

## Report

Return one report in chat: a result table, one line per issue, the gaps and dropouts, and the race rule when used.

## Dispatch

Choose models in this order: the task, `~/.config/liam-mode/overrides.md`, `liam-mode/references/personal.md`, then the strongest model available that fits the job. Name the model each helper ran on.

- T3 Code: use `delegate_task` for a helper on another provider, a user-named setting, a separate checkout (`isolation: "worktree"`) or more helpers than native slots. Call `orchestrator_capabilities` once per thread first. Use the native subagent tool for a same-provider helper that needs no extra settings. Follow each delegate's returned `next` and never poll. Cancel a replaced helper with `task_cancel`.
- Other runtimes: use the native subagent tool, in the background, one per slice.
- No subagent tool: run the slices one after another yourself and say the swarm ran serially.
