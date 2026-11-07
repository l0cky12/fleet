# Read-Only Gmail Inbox Scan + Labeling Proposal

Use when asked to propose label assignments for an inbox WITHOUT mutating anything
(discovery + proposal only). Distinct from `k12-email-org-prompt.md`, which is the
full org/label-creation/build-out. This is the "scan, classify, propose, wait for
approval" pass — the step you do BEFORE bulk-labeling.

## Hard constraints
- NO writes: no label add/remove, no archive/delete/trash, no mark-unread/read,
  no filter create, no draft/send/reply/forward. Only `users.getProfile`,
  `users.labels.{list,get}`, `users.messages.list/get`.
- **Token filename is a hint, not proof.** Always confirm the authenticated
  identity with `users().getProfile(userId='me')` before scanning the wrong account
  (e.g. work `google_token_work.json` vs personal).
- **Refresh tokens in-memory only** on read-only tasks. The skill's standard
  credential pattern writes the refreshed token back to disk; suppress that write
  when the whole job is read-only (`creds.refresh(Request())` but skip the
  `open(...,'w').write`). Keeps the task strictly non-mutating.
- **Omit sensitive content from evidence.** Auth/2FA confirmation codes, password
  reset links, verification codes appear in `snippet`. Do not reproduce them in
  output. Redact/truncate. Delete any temp scan files that captured them when done
  (the scan file stores raw snippets).

## Workflow (all read-only, reliable)
1. **Auth + identity** — `getProfile` to confirm email; report it explicitly.
2. **Enumerate labels** — `labels.list`, then `labels.get` per label to get exact
   `id` (e.g. `Label_8`), `name`, `color`, `messagesTotal`, `messagesUnread`.
   Capture exact IDs — you'll mutate those later; do NOT recreate the labels.
   Verify existing label colors match the intended system (Action red /
   Alerts yellow / Vendor green / Admin blue etc.).
3. **Scan inbox bounded** — `messages.list(q='in:inbox', maxResults=500)`, paginate
   on `nextPageToken`; report query + count scanned. Use `format="metadata"` with
   `metadataHeaders=["From","Subject","Date","To"]` to pull headers + `snippet`
   without MIME bodies — enough to classify, far cheaper than `get` full.
4. **Classify** against the given precedence (e.g. concrete task = Action;
   vendor needing work = Action else Vendor; alert needing investigation = Action
   else Alerts; informational = Admin). Be explicit about ambiguous calls and flag
   them for approval rather than silently choosing.
5. **Produce a proposal, not an action.** Deliver: a per-message table
   (id | sender | subject | date | proposed label | one-line reason), label counts,
   exact label IDs to mutate, and a count of messages you could NOT confidently
   classify (with a proposed skip where appropriate). No writes performed.
6. **Clean up temp files** — scripts and the scan JSON contain raw snippets/2FA;
   delete them before finishing.

## Pitfalls
- `labels.list` alone does NOT return counts; call `labels.get` per label for
  `messagesTotal`/`unread`.
- Messages in INBOX may already carry other labels (Ticket, Action, Admin, etc.).
  Record current labels so the proposal shows deltas, but never remove existing
  labels in a read-only pass.
- Distribution/thread coordination replies (e.g. a manager forwarding tickets or
  "Re:" IT-thread follow-ups) are ambiguous: classifying them as ACTION keeps the
  ticket thread intact vs SKIP for purely-resolved "thanks/it worked" closures.
  Encode your choice in the reason and flag the policy for the user.
- Vendor **marketing/promo** emails (Dell sales, vendor contests, feedback surveys)
  fit the pick one of "bucket as Vendor noise" vs "skip"; state which you used.

## Evidence you should report
- Confirmed authenticated email.
- Query + count scanned (prove the scan was bounded/full).
- Exact label IDs to be mutated later.
- Label counts + number of unclassified messages.