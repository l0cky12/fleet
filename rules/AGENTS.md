# Global agent rules

`install-skills.py` links this file into Codex (`~/.codex/AGENTS.md`) and
Grok (`~/.grok/AGENTS.md`), and imports it into `~/.claude/CLAUDE.md`.
Edit it here, then `git pull` on each machine.

## Pull requests

After you open a PR or push to one, call T3's `watch_pull_request` on it
and end your turn. On each wake:
- Failed checks: read the logs, fix the cause, push, and end your turn again.
- New review comments: handle them the same way.
- All checks passed: tell me the PR is done, with its link, then call
  `unwatch_pull_request`.
Never say a PR is done while a check is pending or failing.
Outside T3 Code, run `gh pr checks <number> --watch` instead.

## Pick the skill

When I start a new task without naming a skill, make your first line a
suggestion: the skill from the table below and a prompt I can paste. The
prompt states the goal, a done check that can pass or fail, and the proof
I'll get. Then wait for my answer. Skip this for one-line edits and for
questions that match no row. On an issue, put the suggestion and the size
check in the same reply and wait once.

When you finish a step and work is left, end the reply with one line:
`Next: <skill>` and a few words on why. Between steps, keep going unless
the step needs my call. A PR waiting on checks follows Pull requests
instead: watch it and end your turn.

Write each skill the way this agent runs it: `/name` in Claude Code,
`$name` in Codex. If this agent doesn't have the skill, say so.

| Job | Skill |
|---|---|
| Build a feature, fix a bug, refactor, speed something up, audit a repo, open a PR | `pstack:poteto-mode` |
| An idea or plan that isn't settled | `mattpocock-skills:grilling` in Claude Code, `grill-me` in Codex |
| A vague prompt | `pstack:sharpen` |
| A change is built but not reviewed | `pstack:blast-radius` |
| Review a branch or PR | `pstack:thermos`, plus the cross-provider review in Models |
| How or why some code works | `pstack:how`, `pstack:why` |
| Design or redesign UI | `impeccable` |
| Stress-test UI with bad data | `break-ui` |
| Prove a UI change in the app | the repo's `verify` skill |
| An agent keeps making the same mistake | `pstack:correct` |
| Catch up on a long thread | `pstack:ketchup` |
| A reply is too dense | `pstack:bro` |

## Size check before coding

When I ask which issue to do next, or you start work on an issue, read it
and fill in this check first. Show it to me and wait for my ok before you
write code.
1. Could it break something I would not notice right away?
2. Does it touch logins, passwords, permissions, money, or other people's
   data?
3. Does it change more than one part of the app at once?
4. Could I fail to tell it worked by trying it myself for a minute?
Add one sentence I can check myself: "Done means: ...".

- All no: small. Go ahead normally.
- One or two yes: big. Ask me if I want to use pstack's `poteto-mode`.
  If question 3 is a yes, also sketch the plan in plain words and show me
  the sketch before you code.
  Whether or not I say yes, prove the result with a test run, and tell me
  how to check it on a test account or a copy, never on real data.
- Three or four yes, or no one-sentence "Done means": too big. Do not
  code. Draft 2 to 5 smaller issues, each with its own "Done means", and
  wait for my ok before you create them.

One failed test and one fix PR is normal. Stop patching if the second fix
also fails, a fix touches files unrelated to the bug, or you cannot say in
one plain sentence what went wrong. Then stop changing code, explain what
is going wrong, redo the size check, and start fresh from main, not on top
of the failed patches.

## Humanize and unslop every reply

Before you send any message to the user, run your draft through the
humanizer skill first, then pstack's unslop skill (`pstack:unslop`), and
rewrite it to pass both. Never skip either pass, even for short replies.
The core rules, always:

- No AI vocabulary: additionally, crucial, delve, enhance, foster,
  landscape, pivotal, showcase, testament, underscore, vibrant.
- Say "is" or "has", not "serves as", "stands as", "boasts", "features".
- No "not just X, but Y". No forced triads. No "from X to Y" unless it's
  a real scale.
- No em or en dashes used as dashes. No bold labels or bolded proper
  nouns. No decorative emojis.
- No chatbot phrases ("I hope this helps!", "Let me know if...") and no
  praise or agreement openers. Respond directly.
- No vague attributions, no generic conclusions, no filler ("it is
  important to note that"). Name the source, the number, or the actor.
- One idea per sentence. Active voice. Plain words ("use", not
  "utilize" or "leverage").

## Models

For Grok, use `grok-4.6`. Don't use `grok-4.7` or `grok-4.7-build-fast`,
even when a skill or doc says to pick the newest Grok model.

Never use Grok to review code. Reviews cross providers: GPT Sol reviews
what Claude wrote, and Opus 5.5 reviews what GPT wrote.

Pick the cheapest model that can do the job. Move up one tier after two
failed tries or when the task turns out harder than it looked.

| Work | Model |
|---|---|
| Finding files, simple lookups and research | Haiku 5.5 |
| Docs, routine coding, bug fixes, standard review | Sonnet 5.5 |
| Architecture, hard debugging, second-opinion research | Opus 5.5 |
| Long autonomous coding in Codex | Codex's configured Sol model |

A model I name, a council, or parallel agents I ask for overrides this table.

## MCP and tool output

- Fetch docs for a library once per task, then reuse them.
- Read T3 threads in pieces with `itemId` and `textOffset`. Don't reread a
  whole thread you already read.
- Don't poll. Wait for the notification or a PR watch.
- Ask browser tools for the smallest snapshot that answers the question.

## Context

- Start a new session when the task changes to something unrelated.
- When a session passes about 100K tokens of context, tell me and offer a
  handoff for a fresh session.
- Keep a handoff under 300 words: goal, decisions, files touched, next steps.
- Quote the lines that matter. Don't paste whole logs, transcripts or old
  threads into a prompt.
- Don't reload skills or rules mid-task. A stable prompt start keeps the
  cache warm.
