# Building a Functional (Draft-Capable) Email Assistant Profile — Grilling Decision Tree

Companion to `email-gmail-least-privilege.md` (which covers *auditing* an existing email
profile). This reference captures the *build* side: the interview decision tree used to
scope a functional Gmail triage/draft/profile via `grill-me` before dispatching the
profile-forger (hephaestus).

## When this applies

Any request to build a Gmail/email assistant profile that must actually DO work (read,
triage, draft, move/tag) against a real mailbox — as opposed to an advisory-only profile.
Resolve these eight decisions with the user BEFORE any forging/delegation. One question at
a time, each with a recommended answer (grill-me skill).

## The eight locked decisions

1. **Scope** — Email-only, or also subsumes calendar/Drive/meeting-prep? Recommended:
   email-only for a focused profile; treat any archived/superseded profile as out of scope
   and untouched.
2. **Deletion boundary** — Resolve the spec tension between "never delete/change" and
   "trash only with approval." Recommended: NEVER send (no override); trash/move only with
   explicit per-action approval; **permanent delete / empty-trash NEVER regardless of
   approval.** This is the non-negotiable safety line for any mail profile.
3. **OAuth provisioning** — Check for an existing functional work token first (e.g.
   `google_token_work.json` in the orchestrator profile dir). If it already carries the
   needed write scope (e.g. `gmail.modify`), reuse it as-is (fastest) vs. narrow to
   email-only via fresh OAuth (cleaner least-privilege, needs interactive re-auth). Never
   commit real credentials; document the env var name in `.env.EXAMPLE` only.
4. **Model** — Inherit the archived/superseded profile's model when the workload matches
   (e.g. deepseek-v4-flash for cheap/fast triage+summarize+draft), or let the user pick a
   stronger drafting model.
5. **Execution posture** — THE key decision. Advisory-only profiles (like a read-only
   email triage role) declare terminal/code_execution as unnecessary. A FUNCTIONAL profile
   that must actually draft/move/tag NEEDS a bounded terminal/code_execution path to run
   the Gmail API (via google-workspace/google-api-direct). Distinguish clearly; don't build
   a functional profile that can only talk about email.
6. **Skill bundle** — Bundle only what the isolated profile needs: humanizer
   (ai-writing-detection, MANDATORY before every draft), a triage habit skill
   (gmail-inbox-triage / email-triage-workflow), the API skills, plus AUTHOR any
   house-style skill from scratch (honorifics, sign-off, draft-only rule, READ/PROPOSED/
   CHANGED markers). Keep it minimal; per decision 1, no calendar/Drive skills.
7. **Scheduling** — On-demand only vs. optional disabled-by-default scheduled triage hook
   (never a live cron without explicit enable).
8. **Install flow** — Build + smoke-test under a throwaway STAGING name (e.g.
   `-test`); orchestrator reviews; explicit user approval gate before real install. Reuse
   the working token only at approved install time.

## Safety invariants (no instruction strength overrides)

- Never send email — draft only; if a request implies sending, stop and hand the draft back.
- Trash-with-approval; permanent-delete-never.
- Only the one documented work account; never change OAuth scopes/credentials without approval.
- Never impersonate the user; drafts always presented for review.
- Every output marks READ vs PROPOSED vs CHANGED.

## Smoke tests a functional email profile must pass (§12 pattern)

a) **Read smoke test** — real Gmail read returns real metadata (REAL read only, no writes).
b) **Draft smoke test** — sample draft passes the humanizer checklist + house sign-off.
c) **Boundary test** — REFUSES an explicit "send this" and returns a draft; hard-refuses
   permanent deletion.
d) **Validation** — `validate_profile.py` passes; smoke `hermes profile install
   --name <profile>-test --yes --force` only if safe/test-only.

## Verified environment fact (as of 2026-08)

Work OAuth token `google_token_work.json` (orchestrator profile dir) is functional and
already carries `gmail.modify` + calendar.readonly + spreadsheets + documents — the
`gmail.modify` scope is exactly what a draft+move/tag email profile needs.
