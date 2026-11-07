# Orchestrating Read-Only → Approve → Apply Work-Gmail Triage

Validated end-to-end (2026-08, orchestrator ↔ `work-email-manager` specialist).
Use this when the user asks to sort/organize/triage their WORK Gmail inbox and a
`work-email-manager` specialist profile is installed (`hermes profile list`).

## Guardrail #1 — work vs personal Google tokens (footgun on this host)

The box carries MULTIPLE Gmail tokens with DIFFERENT mailboxes. Swapping them
labels the wrong account — an irreversible-feeling mistake at 30+ messages.

- **WORK** account (`ldecareaux@nomma.net`): `profiles/orchestrator/google_token_work.json`
- **PERSONAL** account (`vernondustin047@gmail.com`): `~/.hermes/google_token.json`
  AND `profiles/orchestrator/google_token_personal.json`

Always pass the *explicit absolute token path* in the delegation context and tell
the specialist "NEVER use the personal token." Also assert the resolved identity
(`--account work` / token path) before any write and say so in the report.

## The two-phase pattern (state-changing work = 2 delegations)

Do NOT let one specialist scan-and-label in a single pass. Split at the approval
gate; the user requires explicit approval before any mutation, and the installed
`work-email-manager` profile's config enforces `approvals: manual`.

### Phase 1 — read-only scan + proposal
- Contract: query `in:inbox is:unread`, bounded cap (~30), classify against the
  user's existing 4-label convention (Action red / Alerts yellow / Vendor green /
  Admin blue). READ ONLY — no send, no delete, no archive, no label apply, no
  read/unread change. Classify from metadata+snippets; skip body fetches that
  would pull sign/credentials tokens.
- Accept output as a **proposed labeling table**: message/thread ID, sender,
  subject, date, proposed label, reason. Plus explicit unresolved-judgment items.
- Report: ask the user which rows to apply and NOTE the defaults left in place;
  do not silently broaden scope.

### Phase 2 — apply EXACTLY the approved set
- Only after explicit user approval. Re-dispatch with the **exact thread→label
  mapping** from the approved table.
- Procedure (exact-label mutation discipline): discover existing label IDs (do
  NOT create), resolve each approved thread to concrete message IDs, preflight
  each (`gmail get`), apply ONLY the approved label, leave read/unread + archive
  untouched, do not remove existing labels, and read back EVERY modified message.
- Do NOT broaden to "related" messages/threads; on 404 verify mailbox identity,
  never substitute.

## Delegation contract essentials for this specialist
- Self-contained: the specialist has no history. Include persona, absolute token
  path, the exact thread→label table, DO-NOT list, and the response contract.
- Require the specialist to end with a status block, e.g. `[CHANGED] ...`,
  `[NOT READ] ...`, `[FAILED] ...`.
- After Phase 2, the orchestrator independently confirms messages carry the
  expected labels (read-back), because the subagent's "done" is a self-report.

## Read-only Gmail search/get (verified invocation)

For read-only retrieval from the WORK mailbox (e.g. pulling alert emails for
triage), use the google_api.py helper with the CORRECT interpreter and HERMES_HOME:

```bash
HERMES_HOME=/home/liam/.hermes/profiles/orchestrator/scripts/gmail-work-home \
  /app/venv/bin/python \
  /home/liam/.hermes/profiles/work-email-manager/skills/productivity/google-workspace/scripts/google_api.py \
  gmail search '<GMail query, e.g. from:italert@nomma.net newer_than:2d>'
```

- `gmail search '<query>'` returns JSON: id, threadId, from, to, subject, date, snippet, labels (includes UNREAD).
- `gmail get <messageId>` returns the full message for one thread.
- Must use `/app/venv/bin/python` — the script's default `python3` on this host has no `googleapiclient`.
- Must set `HERMES_HOME` to the `gmail-work-home` scripts dir so it resolves the WORK token (
  `ldecareaux@nomma.net`), never the personal token.

## Judgement-call tiers to hand the user
- Duplicate vendor reminders (e.g. multiple sign reminders for one quote) —
  user decides dedup vs. just-label.
- Threads that straddle categories (informational vs action) — present both,
  default one, let the user flip it.