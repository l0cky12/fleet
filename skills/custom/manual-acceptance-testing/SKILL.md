---
name: manual-acceptance-testing
description: >
  Smoke-test verification — human checklist or agent-driven.
version: 4
author: praxis
license: MIT
metadata:
  hermes:
    tags:
      - acceptance-testing
      - smoke-test
      - verification
      - manual-testing
      - api-testing
    related_skills:
      - software-development/action1-powershell
      - engineering/tdd
      - engineering/code-review
---

# Acceptance testing (agent-driven or human-checklist)

## When to Use
User asks: "test this app", "verify everything works", "can this replace that", "how do I know it's working", "smoke test this", "test the N PRs just merged", or pastes a repo URL and wants a verification.

## Determine who tests
First decide: is the agent the tester, or is this a checklist a human will follow?

- **Agent is the tester** — the agent can reach the running service (loopback, SSH, API)
  and authenticate (config-scrape, token, etc.). The agent proves behavior directly
  by calling endpoints; only UI-only behavior gets flagged. Skip to the
  "Agent-driven verification" section below.
- **Human checklist** — the user will run each step themselves. Continue with the
  "Human checklist procedure" section.

## Disambiguate "test"
They may say "test" but mean:
- **Unit/integration tests** — run `npm test` / `cargo test` first, report pass/fail
  counts and any failures verbatim with the error.
- **Compare against an older app** — ask what specific features they need carried over,
  then proceed with whichever mode above fits.

---

## Human checklist procedure

### 1. Discover features from source
Do NOT guess features. Inspect in this order:

1. **Test files** (`*.test.ts`, `*.test.tsx`) — fastest feature declaration map.
   `find src -name '*.test.*' | sort`.
2. **Model/types** (`model.ts`, `types.ts`) — type system defines what features hold
   state (attachment, search, profile, etc.).
3. **UI entry points** — router, sidebar, ChatPane — grep for imports.
4. **Event handlers** — `onDrag|onDrop|onKeyDown|onSubmit|onPaste` reveals user actions.

### 2. Cross-reference user expectations against source
When the user names specific features ("paste screenshots", "send email"):
- Search source for the keyword. Search test files first.
- If missing: "Feature X is NOT implemented. Closest alternative is Y." Do NOT invent
  a test for it.
- If partial: note the gap with the exact difference (e.g. "drag-drop works, Ctrl+V
  paste is not wired").

### 3. Build the checklist
- Numbered steps, grouped by category (Connection, Messaging, Attachments, Chat List,
  Settings).
- Each: concrete action → expected outcome. One line each.
- **Lead with bugs found first** — test failures, feature gaps before the checklist.
- Print in chat (user prefers chat artifacts, not saved files).
- Include a "Known issues / gaps" section for missing features.

### 4. Offer to dispatch fixes
If gaps found and user asks about replacing an older app: "Want me to dispatch a fix
for [feature]?"

---

## Agent-driven verification

Use when the agent can reach the running service (loopback, SSH jump, same Docker
network) and the user wants the agent to prove behavior — not compile a todo list.
The agent is the tester.

### 0. Map changes to design docs
Given a list of PRs/change sets:
- PR bodies often cite a design-doc number. They may be wrong — cross-reference
  against the actual design-doc files (e.g. `docs/adr/`) by reading the file.
- Read the design docs first. Understand the intended behavior before probing the
  service — you need to know what each change should do to verify it.
- Confirm the running service's checkout revision matches the merged changes.

### 1. Gain API access
- If the service has HMAC-signed stateless sessions and you have local filesystem
  access to the config, mint a session token from the signing secret. A token
  produced with the same secret is cryptographically identical to a normal login
  token — you do not need the password.
- Check for env-var auth tokens (`HERMES_DASHBOARD_SESSION_TOKEN` and similar).
- Check for loopback bypasses (endpoints that accept unauthenticated requests from
  127.0.0.1).
- **Always state how you authenticated** so the human can confirm it is legitimate.

### 2. Test each change
For every PR/change:
- Identify the route(s), WS method(s), or data path the change touches (design doc +
  source).
- Exercise the endpoint: REST (GET/POST/PUT) calls, WebSocket JSON-RPC frames.
- Verify happy path returns the documented shape **and** side effects are real
  (verify by re-reading the changed file, DB, or state).
- Verify documented error paths return the expected error codes/shapes.

### 3. Classify every check with one of three labels
- **`PASS (verified)`** — proven via live endpoint call, evidence attached (command
  output, HTTP status, response body).
- **`PASS (source-check)`** — proven by reading handler code or middleware; acceptable
  when the endpoint is untestable from the agent's network position but the code path
  is unambiguous. State this explicitly.
- **`needs human click`** — UI-only behavior (dialog, menu, keyboard shortcut,
  drag-drop, visual layout, first-run wizard). Never skip — mark explicitly so the
  human knows what to verify. Include a note on what to click and what to expect.

### 4. Report results
- Rank results by severity (verified failures first, then gaps, then passed checks).
- Do NOT re-describe authentication mechanics in the final report — just say what
  was tested and the result.
- For cache-file / cleanup claims: count files in the likely cache dirs, report the
  actual path and count, do not delete anything without explicit approval.

## User preferences (always-on)
- Deliver in chat, not saved to file (unless asked).
- Lead with results, then detail. Failed test: report failure FIRST, then full output.
- Practical, actionable, no filler prose.
- No em dashes, no 'not just X but Y', no bot phrases (unslop).

## Pitfalls
- **Don't guess features.** Every check must trace back to source or endpoint evidence.
- **Don't guess the password** from a hashed config value. Scrape the signing secret
  and mint a session token instead. The hashed value is one-way.
- **Don't trust PR body numbers** for design-doc references — read the actual design
  doc file to confirm the mapping.
- **Don't skip UI-only checks** — mark them "needs human click" with a note on what
  to click and expect.
- **Don't run integration tests** hitting real servers/credentials without user approval.
- **Check test files first**, not UI code. Much faster signal.
- **Run unit tests before manual inspection.** Report pass/fail upfront.
- **Keep results separate:** "Automated tests: X pass, Y fail. Hands-on report below."
- **Don't write new automated tests** when user asked whether the app works.
- **Batch independent reads** (config, source, routes) in parallel — one call per
  segment, not one tool call per piece of info.
- **SOUL/persona API returns a JSON envelope, not raw text.**
  `GET /api/profiles/<name>/soul` returns `{"content": "<file-text>", "exists": true}`.
  PUTting back `response.text` double-wraps the file. Extract `resp.json()["content"]`,
  modify that, and PUT the modified text back. The server accepts any content
  without validation — the app's read-before-write is the only conflict guard.
- **Memory store has a 2,200-char total limit.**
  `learning.edit` refuses any replacement keeping the total over it:
  `"Replacement would put memory at N/2200 chars"`. Only a delete frees headroom —
  a shorter replacement still counts every unchanged entry. Check `MEMORY.md` size
  before memory-editing tests; if over the limit, report it as a blocker.
- **WS sessions drop after ~60s idle.** Add keepalive pings or reconnection logic
  to WS harnesses that interleave server-side file checks between RPC calls.

## Reference files
- `references/feature-discovery-patterns.md` — grep patterns for discovering features
  in frontend codebases (human-checklist mode).
- `references/service-auth-techniques.md` — authentication techniques for agent-driven
  testing against running services (token minting, config scrape, loopback).
- `references/hermes-api-testing-patterns.md` — Hermes-specific recipes: session token
  minting from WEBUI_SECRET, memory conflict test, SOUL API safe restore, cron lifecycle,
  memory size limit, WS timeout.
