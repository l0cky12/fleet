# Verified: Completing a task by title from the orchestrator session

Validated 2026-08-28 on the orchestrator profile (personal account). Two tasks
were completed end-to-end with this recipe; both verified via re-read with the
title intact.

## Environment (same as insert recipe)

- Venv python: `/home/liam/.hermes/venvs/google-workspace/bin/python`
- Personal token: `/home/liam/.hermes/google_token_personal.json`
- Helper script written to `/home/liam/complete_task_tmp.py`, run, then `rm`'d.

## Workflow

1. List tasks across ALL Eisenhower lists (showCompleted=True, showHidden=True,
   paginate via nextPageToken, skip deleted=True) so the user's target is found
   even if it lives in an unexpected list.
2. Match by title. User-typed completions are often misspelled or paraphrased
   ("setuop", "doid thios") — the stored task title may also be misspelled
   because the user typed it into Google Tasks that way. Match on the STORED
   title exactly as returned by the API; normalize case for comparison but
   report the exact stored title back to the user. If the match is ambiguous
   (0 or 2+ hits), abort and ask rather than guessing.
3. Fetch the full task, set status="completed", drop server-managed fields,
   update, then re-verify (status == completed AND title non-empty).

## Working snippet

```python
matches = []
tok = None
while True:
    r = svc.tasks().list(tasklist=LIST, showCompleted=True, showHidden=True,
                         pageToken=tok, maxResults=100).execute()
    matches += [t for t in r.get("items", [])
                if not t.get("deleted") and t.get("title") == TARGET]
    tok = r.get("nextPageToken")
    if not tok:
        break

if len(matches) != 1:
    print(f"EXPECTED 1 match, found {len(matches)} — aborting")
else:
    t = matches[0]
    t["status"] = "completed"
    for k in ("kind", "etag", "selfLink", "webViewLink", "position", "updated"):
        t.pop(k, None)
    svc.tasks().update(tasklist=LIST, task=t["id"], body=t).execute()
    v = svc.tasks().get(tasklist=LIST, task=t["id"]).execute()
    print(f"VERIFY: status={v['status']} title='{v['title']}'")
```

## Pitfalls

- Typo-insensitive matching: do NOT "fix" the target title to what the user
  meant — match against the literal stored title. Misspellings cut both ways
  (user's message AND stored task title).
- Duplicates are real: the ⚪ list has held repeated titles ("Eat something"
  x3) and cross-list duplicates ("Set up Conditional Access…"). Exact-title
  matching can return multiple hits — treat that as an abort condition.
- **Case-sensitive in practice:** stored titles like "Fix the homepage so that
  gets the new paper cut URL" (lowercase "paper cut") only match the literal
  string; compare casefolded for the search, echo the original.
- **Match inside the expected list, fall back to all-lists.** 2026-09-01 runs
  completed three tasks (🔴, 🔵 x2) by exact-title match inside the single
  expected Eisenhower list, with `showCompleted=False` for the match pass.
  That is faster and sufficient when the user just read the board in chat and
  named an item from a shown list. Use all-lists search only when the item
  wasn't surfaced this session or could live elsewhere.
- **Idempotency on insert:** before inserting, list the target list with
  `showCompleted=False, showHidden=True` and substring-check the intended
  title (e.g. `'kpolanco' in t['title'].lower()`); abort if a hit exists.
  Two inserts verified this way 2026-09-01 (🔵 trooper, ⚪ KPolanco) — zero
  duplicates created despite the board's history of duplicate tasks.
- **Invisible trailing whitespace in stored titles:** Google Tasks (mobile
  quick-add especially) can save a title with a trailing space that is
  invisible in the UI but makes `== TARGET` fail. When searching by title,
  strip both sides: `t.get("title", "").strip() == TARGET.strip()`. Check
  for 0 hits with the stripped title before widening to substring match —
  trailing space is the usual cause, not a different task entirely.

## Session-context disambiguation for duplicate matches

When the exact-title guard finds 2+ matches (a cross-list duplicate), the skill
says to abort and ask — but session context can break the tie without asking.

**When to disambiguate without asking:**
- The session just surfaced the task in a specific list (morning brief, inbox
  watcher output, or a recent listing the user acknowledged).
- One match lives in that exact list, the other(s) in different lists.
- Complete only the match whose list matches the session context. Do NOT
  touch the other copy — report it as a leftover duplicate for the user to
  decide.

**Do NOT disambiguate when:**
- Neither match's list matches session context.
- Both matches are in the same list (genuine duplicate within one list).
- The user's acknowledgment is ambiguous about which copy they mean.
- In those cases, abort and ask as the guard says.

**After completing the session-context match:**
- Re-verify (status=completed, title non-empty).
- Report the leftover duplicate by name and list, ask if they want it closed.

This avoids a clarification loop when the user is clearly referring to the task
they just saw.
