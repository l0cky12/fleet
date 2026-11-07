---
name: gmail-inbox-triage
description: "ADHD-friendly Gmail: scan, propose, label, filter, habit."
version: 1.1.0
author: Hermes
license: MIT
platforms: [linux, macos, windows]
required_credential_files:
  - path: google_token_work.json
    description: Google OAuth token for the work Gmail account
metadata:
  hermes:
    tags: [Gmail, ADHD, email, labels, filters, Google Tasks, Calendar, cross-account]
    related_skills: [google-workspace, google-api-direct]
---

# Gmail Inbox Triage

ADHD-friendly Gmail organization for low friction, visual triggers, forgiveness, and small daily habits. This skill also covers a staged workflow where work Gmail feeds personal Google Tasks or Calendar.

## When to use this skill

Use when the user asks to organize, classify, label, or monitor Gmail, especially when they mention inbox overload, labels such as Action/Alerts/Vendor/Admin, turning email into Google Tasks, time-blocking email work, or connecting work and personal Google accounts.

## Setup and approval discipline

1. Map source and destination account addresses from the user's message; token filenames are hints, not proof.
2. Inspect existing credentials/scopes without exposing secrets and verify authenticated identities read-only when possible.
3. Discover exact Gmail label IDs, personal Tasks-list IDs, calendar IDs, and calendar time zone before writing.
4. If an existing linked access token is expired, explain that refreshing rewrites the credential file and obtain explicit approval. Reuse the linked token; do not start a new OAuth flow unless required.
5. Use staged rollout: discovery, bounded dry run, separate approvals for labels/Tasks/Calendar, then read-back verification and recurring automation.

**A clarification timeout, silence, or ambiguous reply is not approval.** Never choose a mutation batch after an approval prompt times out, even if a fallback says to use best judgment. Leave data unchanged and ask again or remain proposal-only.

## Workflow

### Phase 1: Scan (read-only)

1. Use the existing work token and bounded query, such as `in:inbox newer_than:7d`.
2. Report query, cap, number scanned, and estimated remaining scope.
3. Snapshot existing labels and sender patterns.
4. Read only enough metadata/body to classify; omit authentication codes, password-reset links, and unnecessary confidential content.
5. Check personal Tasks and Calendar read-only for duplicates and conflicts when crossing accounts.

### Phase 2: Dry run and proposal

For each relevant email report message/thread IDs, sender/subject/date, proposed category/reason, proposed Task title/due date/duration, proposed Calendar block/meeting, duplicates, conflicts, uncertainty, and skip reason.

Use 3-5 labels maximum:

| Label | Color | What goes in |
|---|---|---|
| Action | Red `#ac2b16` | Help-desk tickets, staff requests, things to do |
| Alerts | Yellow `#fad165` | Monitoring, security, PaperCut, Zabbix, system notifications |
| Vendor | Green `#16a765` | Quotes, renewals, licensing, support, suppliers |
| Admin | Blue `#4986e7` | Leadership, policies, all-staff, administrative notices |

Precedence: concrete task/response = Action; vendor requiring work = Action otherwise Vendor; alert requiring investigation = Action otherwise Alerts; informational notices = Admin.

### Phase 3: Separate approvals and controlled writes

Treat Gmail label creation/application, Google Task creation/update, Calendar event creation, and Gmail filter creation as independent mutation classes. If the user approves labels only, apply only exact approved label IDs to exact approved message IDs; do not broaden to related messages or threads. Do not remove existing labels.

Do not send, reply, forward, delete, archive, or alter read/unread state unless separately approved. After every write, read back the target and report actual IDs and per-item success/failure. For exact label-only batches, preflight every supplied message ID first, skip/report already-labeled items, add only the approved label ID, and read back each message individually. On timeout or partial failure, report exact successful/failed items and check by source ID/marker before retrying. Gmail message IDs are account-scoped: a 404 under one account is not proof the ID is globally missing, so verify the selected mailbox identity and do not substitute messages or broaden scope.

### Phase 4: Recurring automation

Only after discovery, dry run, controlled writes, deduplication, and read-back verification work reliably should this become an unattended recurring job. Calendar requires proposal and apply phases because unattended cron cannot reliably wait for interactive approval. Choose and verify a supported delivery target; WebUI origin delivery may not be supported, so local output or a connected channel must be selected.

## Google Tasks and Calendar rules

- Work Gmail is the source; personal Tasks and Calendar are destinations only after explicit confirmation.
- Discover exact destination names/IDs/time zone; never use a default account implicitly.
- Keep personal records minimal: ticket number, short subject, source IDs, and link where possible.
- Store a source marker in Task notes and Calendar descriptions, e.g. `[source=gmail message_id=... thread_id=... ticket=...]`.
- Hermes cron history is not business-level deduplication; persist source IDs/fingerprints, Task IDs, Calendar event IDs, and status.
- Flag security alerts and vendor reminders for human review when they could indicate compromise or a completed quote.

## Labels and filters

If the wrapper lacks label creation, use the Gmail API directly and only after approval. Use only valid Gmail palette colors; see `references/gmail-label-colors.md`. Draft filters from observed senders, show exact rules, and never create them without explicit approval.

## Reference files

- `references/gmail-label-colors.md` — valid Gmail label palette.
- `references/cross-account-automation.md` — account identity, OAuth-scope caveats, staged rollout, deduplication, approvals, and cron delivery.
- `references/thread-reply-watcher.md` — watch one email thread for a reply and alert via cron: state-file script, exact-subject matching, delivery settings, pitfalls.
- `references/exact-label-mutation-evidence.md` — preflight, label-only mutation, per-message read-back, and evidence reporting.

## Pitfalls

- Thread reply watchers: seed the state file on first run (silent), then alert only on new EXTERNAL senders; exact-subject or thread-id lookup, never a broad `in:inbox` scan.
- `gmail.modify` is not send-proof; enforce no-send through narrow tool exposure and policy.
- Verify both authenticated identities before cross-account writes.
- Existing-account setup comes first; refresh only after explicit approval.
- Tasks/Calendar may use a different account; discover exact IDs before writing.
- Business deduplication is separate from Hermes cron history.
- Keep labels to 3-5; do not create year labels or duplicate Ticket labels.
- Filter approval is mandatory; delete/bulk-delete operations require approval.
- Label colors are strict; yellow labels need dark text.
