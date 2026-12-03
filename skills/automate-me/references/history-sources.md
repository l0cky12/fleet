# Where the owner's prompts live

Only prompts the owner typed are useful. `scripts/extract-prompts.py` applies the filters below. Do not read these stores by hand. The stores are per machine, so run the extractor on each machine the owner uses, or ask which ones hold the history.

| Harness | Store | What the extractor keeps |
| --- | --- | --- |
| T3 Code | `~/.t3/userdata/statev2.sqlite`, table `orchestration_v2_projection_messages`; older `state.sqlite`, table `projection_thread_messages` | User role, not created by an agent |
| Claude Code | `~/.claude/history.jsonl` (field `display`); `~/.claude/projects/*/*.jsonl` | Typed by the user, not a sidechain; skips temp and probe folders |
| Codex | `~/.codex/sessions/**` and `~/.codex/archived_sessions/**` | User message items; skips subagent sessions |
| Grok | `~/.grok/sessions/*/prompt_history.jsonl` (field `prompt`) | Strips the T3 wrapper; drops agent-written briefs by their opening lines |

Hermes (`~/.hermes/state.db`, table `messages`) is not read. Its store is nearly empty. Add it only if the owner asks.

## Noise the extractor drops

Automatic "continue" messages, pull request watcher pings, sub-agent briefs, T3 agent-message notices, skill and command echoes, and system reminders.

## Redaction and sensitive prompts

Tokens, keys and passwords become `[REDACTED]`. Email addresses become `[EMAIL]`. Prompts with school-record terms (student, IEP, 504, FERPA, guardian, parent, grade, diagnosis, medical, suspension) are dropped and counted. The check runs on the full prompt before it is cut to 900 characters. T3 Code thread titles are not exported. They are never written to the digest.

## Duplicates

The same prompt often appears in both T3 Code and Claude Code. The extractor removes duplicates within each harness. `all-prompts.tsv` merges identical text across harnesses into one row and keeps the number of copies in its `repeats` column.
