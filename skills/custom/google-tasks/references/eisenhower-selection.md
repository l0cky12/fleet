# Eisenhower List Selection

When the user says "pick the right list" for a new task, use this decision table.
The user has four Eisenhower lists identified by emoji title; "My Tasks" is the
catch-all default.

## Decision Table

| Task characteristics | Correct list |
|---|---|
| Has a due date, urgent deadline, or the user explicitly says "remind me" / "important" / "urgent" | **🔴 Important + Urgent** — tasks that need action now |
| Work/infrastructure task with no due date: planned changes, emails to send, docs to write, non-urgent follow-ups | **🟡 Important + Not Urgent** — most routine work lands here |
| Quick errand, shopping list item, low-stakes to-do that is time-sensitive but not strategically important | **🔵 Urgent + Not Important** — interruptions |
| Idea, "someday maybe", optional reading, nice-to-have | **⚪ Not Important + Not Urgent** — aspirational / someday |
| None of the above fit, or the task doesn't have a clear category | **My Tasks** — the default catch-all |

## Selection Rules

1. **Due date shifts right.** A 🟡 task with "due today" moves to 🔴. A ⚪ idea with
   "needs to happen by Friday" moves to 🔵.
2. **Defer to the right.** When a user says "pick the right list," 🟡 is the safe
   default for work tasks. It is the largest list and the one where most planned
   infrastructure work lives. Only bump to 🔴 when the task actually has a
   near-term deadline or the user flagged urgency.
3. **NOMMA IT work tasks** (change requests, infrastructure emails, backup planning,
   admin follow-ups) → **🟡 Important + Not Urgent** unless a due date or urgency
   flag is attached.
4. **Personal reminders** → **🔴 Important + Urgent** (per user preference: "REMIND ME
   things go to 🔴"). See memory note on EISENHOWER lists.
5. **Don't overthink — one tier up from the obvious fit is conservative enough.**
   Tasks are moveable. Default to 🟡 for most things, 🔴 for urgent, and let the
   user reclassify.

## Verification After Insertion

After inserting, re-read the destination list and confirm the task's list ID matches.
Eisenhower list IDs are stable (see `references/orchestrator-insert-recipe.md`) but
verify on every session that the ID still maps to the expected emoji title.

## Parsing quadrant phrases in MOVE requests

When the user says "put X under <quadrant>" or "move X to <quadrant>", they name the
quadrant in words, not emoji — and word order varies. "not urgent but important" and
"important not urgent" (incl. dictation typos like "nbot") both mean 🟡. Map:
- "important + urgent" / "urgent + important" → 🔴
- "important but not urgent" / "not urgent but important" / "important not urgent" → 🟡
- "urgent but not important" / "not important but urgent" → 🔵
- "not important + not urgent" / "neither" → ⚪

Treat a move like any mutation: exact-match the source task title inside the source
list (abort on 0 or multiple hits), then `tasks().move()` and verify at the
destination AND gone from the source. Stored titles can contain doubled spaces from
dictation ("Pull the  cadets...") — build the match string with those spaces kept;
`.strip().lower()` on both sides is enough normalization.