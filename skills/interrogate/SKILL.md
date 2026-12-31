---
name: interrogate
description: "Use for 'interrogate', 'adversarial review', 'multi-model review', 'challenge this', 'stress test this code', 'find blind spots' or 'tear this apart'. Adversaries try to break a change or design, and only findings proven by a run survive."
---

# Interrogate

Several adversaries try to break a change or a design. A finding survives only when a run proves it. Report findings. Do not apply fixes.

Open a todo list with one entry per phase: Frame, Fan out, Verify, Report.

## Frame

The scope is what the user names. Otherwise it is the branch diff from its merge base through the working tree, including uncommitted changes.

Restate the intent in your own words, from the user's message, the commits and the PR description. Ask the user when the intent is unclear. Do not guess it.

## Fan out

1. Pick the adversaries from [Dispatch](#dispatch). Use at least two, from different model families when possible.
2. Give each adversary its own worktree with the scope's uncommitted changes copied in. Repros stay in that worktree.
3. Send all dispatches in one message and run them in the background. Each brief carries the scope, the intent and this text:

> Break this change. Prove each finding with a run against the real code, such as a failing test, a repro script, or command output that shows the wrong behavior. For a design or plan, run a prototype or probe the current tree. Report each finding with a title, the exact command, the output it printed, and the output the intent requires. Leave out anything you did not run. That includes style, naming, structure, and risks that need a future change to matter. No findings is a valid result.

If an adversary returns nothing, continue with the rest and record the dropout.

## Verify

Rerun each finding's command yourself. Keep a finding when the output shows the failure and the failure breaks the intent. Drop the rest. Merge findings that share a root cause.

Do not rank adversaries or pick one list. Adversaries find different failures, so every verified finding stays.

## Report

- **Intent**: your restatement.
- **Findings**: for each verified finding, the command, its output, how it breaks the intent, and which adversaries found it. Write "no verified findings" when none survive.
- **Dropped**: for each adversary, how many findings you dropped and why.

## Dispatch

Choose models in this order: the task, `~/.config/liam-mode/overrides.md`, `liam-mode/references/personal.md`, then the strongest models available from different families. Name the model each adversary ran on. An adversary never reviews its own implementation.

- T3 Code: use `delegate_task` for adversaries on another provider or a separate checkout (`isolation: "worktree"`). Call `orchestrator_capabilities` once per thread first. For a remote adversary, send a reachable commit or the full patch including new files. Follow each delegate's returned `next` and never poll.
- Other runtimes: use the native subagent tool, in the background.
- No subagent tool: say interrogate ran as a single self-review, which is not an independent gate.
