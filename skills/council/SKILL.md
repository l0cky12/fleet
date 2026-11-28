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
Otherwise use these three, each at `xhigh` reasoning effort:

| Member | Model |
| --- | --- |
| Claude | The newest Claude Opus model. |
| Codex | The newest GPT Sol model, an id shaped `gpt-<version>-sol`. |
| Grok | `grok-4.6`. Never `grok-4.7`, and never a Fast or `build-fast` variant. |

For Claude and Codex, the newest model is the one with the highest version
number in the provider's live model list. Look it up each time the council
runs. Do not take their version number from this skill, an older PR, a memory,
or your own knowledge, because the providers release new models.

In T3 Code, call `orchestrator_capabilities` and pick the Claude and Codex
models from its list. If the short list leaves one out, call it again with
`search` (for example `sol` or `opus`). For Grok, use `grok-4.6` even when a
newer Grok is listed. Then call `delegate_task` once per model, in parallel:

| Member | Provider | Effort option |
| --- | --- | --- |
| Claude | `claudeAgent` | `effort`: `xhigh` |
| Codex | `codex` | `reasoningEffort`: `xhigh` |
| Grok | `grok` | `reasoningEffort`: `xhigh` |

Elsewhere, run Claude with the harness's subagent tool, model alias `opus`
(the alias always points to the newest Opus) and effort `xhigh`. Run Codex and
Grok through their CLIs. Look up the newest Sol model first:

```bash
SOL=$(codex debug models | python3 -c 'import json, re, sys
ids = [m["slug"] for m in json.load(sys.stdin)["models"]
       if re.fullmatch(r"gpt-[\d.]+-sol", m["slug"])]
print(max(ids, key=lambda s: [int(n) for n in re.findall(r"\d+", s)]))')
GROK=grok-4.6

codex exec -s read-only -m "$SOL" -c model_reasoning_effort="xhigh" \
  --ephemeral -C <repo> -o <reply-file> "<brief>"

grok -p "<brief>" -m "$GROK" --effort xhigh --sandbox read-only \
  --always-approve --no-subagents --cwd <repo> > <reply-file>
```

If a lookup finds no model, a chosen model does not accept `xhigh`, you
cannot reach all three providers, or a named member is unavailable, report it
instead of substituting.

Give each delegate the request and relevant context. For review or feedback,
keep their work read-only. Collect their responses and summarize the useful
findings, disagreements, and recommended next steps.

For a code review, ask each delegate for a score out of 10.
Count each full review pass as one round.
A fresh review after fixes starts a new round.

If the work ends in a pull request, put the results in the PR description.
Put this section before the model and harness line at the end:

```markdown
## Council review

Rounds: 2

| Delegate | Round 1 | Round 2 |
| --- | --- | --- |
| `<claude model id>` | 7/10 | 9/10 |
| `<codex model id>` | 8/10 | 10/10 |
| `<grok model id>` | 8/10 | 9/10 |
```

Name each delegate by the model id it ran on.
If a delegate gives no score, write `no score`. Do not invent one.
If the PR is open, edit the description. Do not post a comment for this.
If there is no PR, put the same results in the final reply only.

If you agree with their recommendations, make the changes and request a fresh
review after. Continue this process until all delegates are satisfied with the
outcome.

Do not let repeated reviews result in scope creep. It is your job to fight to
keep scope limited.
