# Cross-account email-to-task/calendar automation

Use this reference when Gmail triage is connected to Google Tasks or Calendar across separate work and personal accounts.

## Account boundary

- Work account: read and classify work Gmail; apply approved Gmail labels only.
- Personal account: read Google Tasks/Calendar and create personal Tasks or events only when explicitly authorized.
- Verify the authenticated identity for both accounts before any mutation. Never infer the personal destination from whichever token happens to be default.
- Use explicit account-specific adapters or tool names such as `work_gmail_*` and `personal_calendar_*`; do not expose broad send/reply/delete tools to unattended triage.

## OAuth scope caveat

`gmail.modify` is required for applying labels but also carries Gmail mutation capability that includes sending. OAuth scope alone cannot enforce "label but never send." Enforce that safety boundary by exposing only search/read/list-label/apply-label operations and by refusing outbound mail in workflow policy. Treat this as defense-in-depth.

Google Tasks is outside the basic Workspace wrapper in some Hermes installations and may require direct Google API access or a narrowly scoped MCP/server adapter. Personal Calendar event creation requires a write-capable Calendar scope; read-only availability access is not enough.

## Safe rollout

1. Discovery: verify account identities, token metadata/scopes, label IDs, Task-list ID, calendar ID/time zone, and available tools without changing Google data.
2. Dry run: classify a bounded inbox window and produce proposed labels, Tasks, and time blocks without mutations.
3. Controlled writes: enable Gmail labels and Tasks after reviewing dry-run results; keep Calendar proposal-only initially.
4. Apply phase: perform approved Calendar mutations in an interactive session or explicit second-stage job. Do not rely on an unattended cron run to pause for approval.
5. Automation: schedule triage only after deduplication and read-back verification work reliably.

## State and deduplication

Hermes cron execution history is not business-level idempotency. Persist a separate state record keyed by work-account + Gmail message ID, with thread ID/fingerprint fallback, classification, Task ID, Calendar event ID, and status. After uncertain API timeouts, read back or search by source marker before retrying.

Store a compact source marker in Task notes and Calendar descriptions, for example:

```text
[source=gmail message_id=... thread_id=... ticket=...]
```

## Cron delivery

A scheduled job needs a deliberate delivery target. In WebUI, use local output or a supported connected channel rather than assuming origin delivery will return to WebUI. Verify execution status and delivery status separately.
