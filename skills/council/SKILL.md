---
name: council
description: Trigger this if the user says 'council'.
---

# Council

Before an audit, address outstanding PR comments, fix known issues, and run
relevant checks. Give council the updated implementation; do not defer known
fixes until reviews return. If the user wants to discard the implementation
and explore new ideas, skip fixes to code being replaced.

Bring in three delegates to help with the user's request, usually for review
or feedback. If the user's instructions name council members, use those.
Otherwise use the latest Claude Opus, the latest GPT Sol, and the latest GPT
Astra model, each at `xhigh` reasoning effort. Grok is not a council member.

In T3 Code, call `orchestrator_capabilities` with `search` set to `opus`,
`sol` and `astra` to find each one. Then call `delegate_task` once per member,
in parallel:

| Member | Provider | Effort option |
| --- | --- | --- |
| Opus | `claudeAgent` | `effort`: `xhigh` |
| Sol | `codex` | `reasoningEffort`: `xhigh` |
| Astra | `codex` | `reasoningEffort`: `xhigh` |

Elsewhere, run Opus with the harness's subagent tool at effort `xhigh`. Run
Sol and Astra through the Codex CLI, once each:

```bash
codex exec -s read-only -m <model id> -c model_reasoning_effort="xhigh" \
  --ephemeral -C <repo> -o <reply-file> "<brief>"
```

If a chosen model is missing, does not accept `xhigh`, you cannot reach a
provider, or a named member is unavailable, report it instead of
substituting.

Give each delegate the request and relevant context. For review or feedback,
keep their work read-only. Collect their responses and summarize the useful
findings, disagreements, and recommended next steps.

Check each finding against the code as it arrives. Do not edit files until
every delegate has finished the round.

For a code review, or when the user says `council N`, ask each delegate for a
score out of 10. In `council N`, N is the target score, not a round count.
Tell delegates to flag low-value or redundant tests, and not to take points
off for a missing permanent test on a narrow fix or UI polish when you give
proof it works.
Count each full review pass as one round.
A fresh review after fixes starts a new round.

If the work ends in a pull request, put the results in the PR description.
Put this section before the model and harness line at the end:

```markdown
## Council review

Rounds: 2
Stopped: agreed

| Delegate | Round 1 | Round 2 |
| --- | --- | --- |
| `<opus model id>` | 7/10 | 9/10 |
| `<sol model id>` | 8/10 | 10/10 |
| `<astra model id>` | 7/10 | 9/10 |
```

Name each delegate by the model id it ran on.
Write `Stopped: agreed` when the loop ended early, or `Stopped: round 5 cap` when the cap ended it.
If a delegate gives no score, write `no score`. Do not invent one.
If the PR is open, edit the description. Do not post a comment for this.
If there is no PR, put the same results in the final reply only.

If you agree with their recommendations, make the changes and request a fresh
review after. Repeat until all delegates are satisfied or round 5 ends,
whichever comes first.

Round cap:
- Run at most 5 rounds. This cap beats any "until 10/10" or "until they
  agree" wording in the request. Only the user can name a different number.
- Say which round you are on in every update.
- Fix a finding only if it is a bug or breaks something the user asked for.
  Put taste and polish items in a "not done" list. Do not fix them.
- Stop before round 5 if all three scores reach the target and every finding is
  minor, or if the same finding comes back two rounds in a row. The target is
  N from `council N`, or 9 when the user gave none.
- After the last round, stop. Do not start another one. Report the final
  scores, the "not done" list, and why you stopped. A delegate that gave no
  score or has not replied is not approval.

Do not let repeated reviews result in scope creep. It is your job to fight to
keep scope limited.
