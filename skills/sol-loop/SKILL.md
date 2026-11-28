---
name: sol-loop
description: Use when the user says "sol loop".
---

# sol-loop

Have an outside model review your change in rounds. Fix what it finds with
the smallest change, and push back on scope creep.

## Reviewer

1. Codex, unless `codex-limits.sh` in this skill's folder prints `BLOCKED`
   or Codex hits a usage limit. Pick the model and effort for each round
   from "Reviewer model selection".
2. Then Grok.
3. If both are out, a Claude model stronger than the one that wrote most of
   the change: Fable for Opus, Opus for Sonnet or Haiku. If Fable wrote it,
   wait until Codex or Grok has usage again.

Once a loop moves to a fallback, it stays there. Run each round read-only
in the background, wait for it to exit, then read `<reply>`. Every round is
a fresh run with the full brief and the findings so far.

```
codex exec -s read-only -m <model> -c model_reasoning_effort="<effort>" \
  --ephemeral -C <repo> -o <reply> "<brief>"
grok -p "<brief>" -m grok-4.6 --effort high --sandbox read-only \
  --always-approve --no-subagents --cwd <repo> > <reply>
cd <repo> && claude -p "<brief>" --model <fable|opus> --permission-mode plan > <reply>
```

A timeout, error or empty reply is not approval.

## Reviewer model selection

Select the Codex model and reasoning effort independently for each round.

### Terra: gpt-6.1-terra

- Low: documentation-only changes.
- Medium: simple UI, styling, and configuration changes that do not affect
  security or permissions.
- High: routine bug fixes, small features, tests, and follow-up verification
  of resolved findings.

### Sol: gpt-6.2-sol

- Medium: standard initial reviews, multi-file changes, and changes affecting
  multiple components.
- High: security, authentication, authorization, concurrency, database
  migrations, data loss risks, complex architecture, and disputed findings.

### Selection rules

- Prefer Terra when the change is low risk.
- Prefer Sol when the change is complex or high risk.
- Use Terra High for routine follow-up verification.
- Use Sol High to resolve disputed blocker findings.
- High-risk changes require final approval from Sol High.
- If the risk is uncertain, use Sol Medium or High, depending on the
  potential impact.
- Do not escalate solely because of diff size.
- Do not downgrade a high-risk review to save usage.
- Once the loop switches to Grok, remain on Grok.

## Rounds

Review the diff from `git merge-base HEAD origin/<base>` to the working
tree, the same diff every round. Run the checks first. The repo's
`AGENTS.md` sets the round limit, or else 3.

Round 1 brief:

```
Review only. Do not edit, commit, push, comment on PRs, or start subagents.
Repo: <abs path> Base: <sha> Intent: <intent> Out of scope: <scope> Checks: <results>
<repo review guidelines from AGENTS.md>
See: git diff <base> [-- <paths>]; git status --short (read untracked).
Find bugs, broken callers, mismatch with intent. Flag code the intent doesn't need.
blocker = intended case wrong. should = real bug callers will hit. nit = the rest.
Reply:
VERDICT: APPROVE or CHANGES
S1 [blocker|should|nit] <file>:<line> <claim>. Fix: <suggestion> (stable ids)
```

Later rounds send the same brief, the list of findings so far, and what
changed. For each finding, agree and make the smallest fix, disagree with
evidence, or decline a nit as a follow-up.

## Stop

- Approved: APPROVE with no blocker or should open. A high-risk change needs
  that APPROVE from Sol High, unless the loop has moved to a fallback.
- Stuck: a dispute survives two replies, or the rounds run out. Show both
  sides and let the user decide.
- No reviewer could run: put a "Not reviewed" warning at the top of the PR
  description and follow the repo's rule for a review that can't run.

Add to the PR description:
`Reviewed with sol-loop: <N> rounds with <model and effort per round>. Sol verdict: approved`
