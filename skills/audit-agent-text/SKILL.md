---
name: audit-agent-text
description: "Cut a repo's agent-facing text (AGENTS.md, skills, rules, spec docs) down to what earns its context window. Turn enforceable claims into lints and tests, then measure what is left with a blinded ablation across Claude, Codex and Grok."
disable-model-invocation: true
---

# Audit agent text

Text an agent reads costs context and can mislead. Keep a sentence only if no check can say it and a measurement shows it helps. Run the steps in order. Do not delete prose you have not classified, and do not keep prose because it sounds useful.

## 1. Inventory

List every agent-facing file with its byte size: AGENTS.md and CLAUDE.md, skill folders, cursor and grok rules, architecture and spec markdown. Split human docs (README, measurement reports) from instructions, and say which you leave alone.

Put each claim in one bucket:
- Restates code or types: delete.
- Enforceable by a machine: write the lint, type, test or CI step, run it on the repo, then delete the prose.
- Judgment a check cannot make: keep only if it is short.

Claims that are usually enforceable: tool and runtime versions (`engines` plus `engine-strict`), command order (CI already runs it), PR body format (a CI job that reads the PR template), design tokens and scales (a test over the CSS), forbidden words in UI copy, doc links and paths that must exist, a doc's required headings, a doc that duplicates a test table (make the test the spec).

A new lint often finds a real violation. Do not rewrite the code to hide it. Add the known exception to an explicit list in the test, and make the test fail when a listed exception no longer occurs.

A lint over docs must pass when the docs are absent, or it will break the ablation. Leave it out of the ablation base.

## 2. Prune

Replace each enforceable claim with its check, delete the prose, and shrink the root file to what no check can say. Run typecheck and the full test suite. Keep this as one change you can show.

## 3. Ablation

Fix everything below in a pre-registration file before the first run, and record its SHA-256.

Conditions, on one clean base commit that differs only in text:
- A: the full original text set.
- B: domain docs only, per task.
- C: the minimal root file only, no skills, no extra docs.

Tasks: one or two real open issues with an objective rubric. Write hidden probes against a stable public seam and tell the agents that seam in the task text. Validate every probe three ways before any run: a reference solution passes all of them, the untouched base fails most of them, and each negative probe (a rule that must not fire) first proves the positive path works, so a do-nothing change cannot pass it.

Score out of 100: probes 60, gate 20 (typecheck, full suite), blind judge 20. The judge is a different model from the implementers. It sees the issue and the non-markdown diff, relabeled and shuffled, and nothing else.

Prune rule, decided now: keep the larger text set only if its median beats the smaller set by a fixed margin (2 points works). Ties delete. Per-agent medians are reported and never decide. A file no run opened is deleted whatever the score.

Runs: 3 fresh replicates per task, condition and agent. Each run gets a one-commit clone with no remote, branch name or history that shows its condition.

Per-agent isolation, so your own global rules do not leak in:
- Claude: `CLAUDE_CONFIG_DIR=<empty dir>`, credentials by symlink. It reads AGENTS.md on its own. Flags: `-p --model <id> --output-format stream-json --verbose --no-session-persistence --dangerously-skip-permissions`.
- Codex: `CODEX_HOME=<empty dir>` with `auth.json` by symlink and a one-line config. Flags: `exec --ignore-user-config --ephemeral --json --dangerously-bypass-approvals-and-sandbox -m <model>`.
- Grok: `HOME=<empty dir>` with `.grok/auth.json` by symlink, and `--trust`, or it ignores the repo's AGENTS.md. Flags: `--always-approve --output-format stream-json -p`. Grok also lists `.cursor/skills` in its prompt. Claude and Codex do not.
- Symlink credentials, never copy them, so a token refresh updates the one real file.
- Set a fake HOME for all three and symlink only the browser tool caches the skill needs.

Run at most 3 at a time. At 6 at a time, about half the Codex and Grok runs died on service errors ("workspace routing discovery failed", "did not answer within 300s"). Those say nothing about the text. If you widen the rerun rule, write the amendment with a timestamp before you grade anything, and report a cell that never completed as missing, not as zero. Do not grade or run tests while agents run, because load makes timing tests flaky.

## 4. Audit and report

Per run, from the transcript: which text files had their content come back in a tool result, and whether any call reached outside the clone. Match on tool output, not on a file name in a command, because a glob or `rg --files` names a file without opening it. Separate "was in the system prompt" from "was opened".

Show a scorecard: median and mean by task and condition, per-agent medians, probe counts, the prune-rule verdict for each text set, files never opened, and where more text scored lower. Delete what fails the rule. Turn any failure that recurs across runs into a test or lint, not new prose.

## Done

The scorecard is shown with its pre-registration hash, every deleted file is named, and `npm test` (or the repo's suite) passes on the pruned tree. Say which runs were discarded for service errors and how many replicates each cell has.
