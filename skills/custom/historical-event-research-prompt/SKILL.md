---
name: historical-event-research-prompt
description: "Use when deep researching a historical event for the vault."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [prompt-engineering, deep-research, history, obsidian]
    related: [deep-research-prompt-authoring, vault-note-capture]
---

# Historical event research prompt

## When to use

Liam wants deep research on a historical event with the deliverable being an evidence-graded Obsidian note in `/home/liam/My Vault/Hermes/`. Trigger phrases: "build me a prompt for <event>", "research <event> and write a note", "same thing but for <event>". For historical FIGURES, `deep-research-prompt-authoring` has the Francis Marion variant; this skill holds the generalized EVENT template validated 2026-09-26 (post-WW2 European reconstruction).

## Workflow

1. Identify any YouTube lead via oembed (web_extract always fails on YouTube): `curl -s 'https://www.youtube.com/oembed?url=<URL>&format=json'`
2. Fill `references/historical-event-prompt-template.md`: replace the TOPIC block with a one-paragraph scope (what, when, where, aspects to cover) and the LEAD line. Change nothing else.
3. Deliver the whole prompt in ONE fenced code block. The template contains triple-backtick fences, so the outer fence must be 4 backticks.
4. If asked to run it, follow `deep-research-prompt-authoring` §Executing an authored prompt (preamble file + spec file, or delegate_task with execution preamble).

## Hard rules baked into the template (never remove when adapting)

- Double verification: Phase C grades every claim; Phase C2 re-verifies against DIFFERENT sources. Liam's standing requirement ("verify, verify again").
- Vault verification (Phase C3): `related` frontmatter links must point to 3 existing, non-empty vault notes the researcher opened and read; `tags` must be tags already in use in vault frontmatter, never invented.
- Approval gate: full draft printed in chat, WAIT for approval before any file write.
- `date_created` in frontmatter. Sources in exactly three categories: Primary / Secondary / Lead-only (not used as authority). Each bullet: `[Title, what it is](URL) (accessed YYYY-MM-DD)`.
- Critical info highlighted `<mark style="background:#ffd43b;color:#000">...</mark>`; selective, not every sentence.
- No QUALITY RULES / SELF-CHECK section headings; a single STANDARDS section closes the prompt.

## Pitfalls

- Outer fence 4 backticks or the nested template fences break.
- Vault path: `/home/liam/My Vault/Hermes/` — capital V and H, spaces matter; `ls` before writing.
- The lead video goes in Lead-only sources, never cited as authority for any claim.
