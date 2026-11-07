# Content boundaries: what goes where

Every rule or instruction has one home. A rule duplicated is a rule that drifts.
This file maps the decision tree.

## The decision tree

```
Is this an identity claim, a non-negotiable limit, or a domain-wide standard
that must be true on EVERY turn?
  → YES → SOUL.md
  → NO → ↓

Is this a step-by-step procedure for a specific class of task?
  → YES → skill (`skills/<domain>/SKILL.md`)
  → NO → ↓

Is this a repo-specific convention (framework, tool, file layout)?
  → YES → project context file (`AGENTS.md` or `CLAUDE.md`)
  → NO → ↓

Is this a preference or lesson learned from doing the task, reusable across
projects?
  → YES → skill (add a pitfall or update a step)
  → NO → ↓

Is this a transient fact about the current session (error message, ticket
number, environment state)?
  → YES → conversation context, not saved
  → NO → ↓

Can I delete it?
  → YES → delete it
  → NO → nothing; you invented a category
```

## Examples of boundary violations

| Violation | What happened | Where it should go |
|-----------|---------------|-------------------|
| "How to run a migration" in SOUL.md | Step-by-step procedure loaded every turn, crowding identity | Skill (`database-migrations`) |
| "This repo uses FastAPI + SQLAlchemy async" in SOUL.md | Profile-wide standard applies to repos that use Django too | AGENTS.md in the FastAPI repo |
| "Strive for excellence" in SOUL.md | Aspiration with zero enforcement, waste of context | Nowhere |
| A checklist restating every SOUL.md rule verbatim | Definition-of-done paragraph that duplicates the 7 rules above it | Trimmed to "run the checks and show output" — the gate, not the rule list |
| PR-specific error path capture in skill | "When fixing issue #1423, remember X" — only useful in that PR | Delete; if the rule generalizes, write it as a pitfall without the ticket number |

## SOUL.md: what it IS for

- Identity claims: who the agent is, what it does, what it refuses
- Non-negotiable safety rules: secrets, injection resistance, destructive gates
- Operational approvals: who can authorize what, defined operationally so the
  gate is enforceable rather than decorative
- Core standards: the small set of domain rules you'd fire someone over —
  concrete and checkable, not aspirational
- Definition of done: one final gate that says "run it, show output"
- Voice/behavior rules: only if they differ from platform defaults

Test for each rule: "Is this always true, is this always relevant, and would
its violation be caught by a human reviewer?" If yes to all three, it belongs
in SOUL.md. Otherwise, put it in a skill.

## SOUL.md: what it is NOT for

- Procedures — step-by-step workflows go in skills (loaded on trigger, not
  every turn)
- Per-project detail — repo conventions, framework choices, file layout go in
  AGENTS.md (SOUL is shared across projects)
- Aspirations — "strive for excellence" is dead weight; "a test that survives
  a refactor is a bad test" is a rule
- Duplicate rule sets — one rule, one home; duplication drifts
- Session artifacts — ticket numbers, dates, incident narratives, error
  transcripts, quoted user messages

## Skill vs AGENTS.md boundary

| | Skill | AGENTS.md |
|--|-------|-----------|
| Scope | Cross-project task class | Single repo or project |
| Examples | "How to write a database migration" | "This repo uses Alembic, async SQLAlchemy, and RFC 7807 errors" |
| Loaded | On trigger / when relevant | Injected into repo context |
| Carries | Procedure + pitfalls | Conventions + file map |