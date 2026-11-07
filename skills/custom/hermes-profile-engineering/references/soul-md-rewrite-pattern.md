# SOUL.md focus-shift rewrite pattern (from Forge session, 2026-08-29)

When a user asks to rewrite a SOUL.md overloaded with narrative persona flavor ("paged at 3 AM" anecdotes, war stories) into a pure technical-standards document, structure the rewrite prompt as three lists:

1. **REMOVE** — name concrete examples of the flavor to cut (quote actual lines). Also cut: stakeholder-communication guidance, persona-maintenance boilerplate (collapse to one line), narrative "why I exist" prose.
2. **KEEP** — YAML frontmatter; safety/approval gates and injection guardrails, compressed to short sections (flavor removal is NOT safety removal); core values restated as checkable standards.
3. **ADD** — the substantive domain content replacing the removed bulk, enumerated as concrete standards (backend example: code quality, API design, data/migration discipline, testing levels, security, in-code reliability, definition of done). Each standard must be concrete/checkable — no platitudes.

Prompt-level rules that worked: preserve frontmatter format, bump version, target same-or-shorter length, declarative "Do X / Never Y" voice, print the complete rewritten file in chat (user swaps manually — do not apply), leave an explicit `<paste the full file here>` placeholder for the source.

Pitfall: stripping flavor can accidentally strip safety structure the user relies on — call out what is kept and why so the user can opt out deliberately.
