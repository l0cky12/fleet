# K-12 IT Admin Email Organization Prompt (ADHD-Friendly)

A self-contained prompt for setting up an ADHD-friendly Gmail organization
system for a K-12 IT admin. Designed for low friction, 3-5 labels, forgiving
restart, and minimal daily effort (~5 min/day).

## When to use this

When the user (a K-12 IT admin) asks for email organization help — scan
their inbox, analyze existing labels, propose a minimal label system, apply
labels to inbox + archive, and set up auto-filters.

## The Prompt

Drop the full text of `references/k12-email-org-prompt.md` into a new
conversation as the initial instruction.

## Execution Workflow

1. **Scan** — Read inbox (last 50), list all existing labels with counts,
   analyze sender patterns by domain
2. **Propose** — Recommend 3-5 labels (red/yellow/green/blue), daily habit
   (5 min), restart protocol
3. **Create labels** — Use `users().labels().create()` with valid palette
   colors from `references/gmail-label-colors.md`
4. **Label existing inbox** — Iterate inbox messages, apply labels by
   sender/subject pattern
5. **Label archive** — Use the bulk-labeling pattern from
   `references/gmail-bulk-labeling.md` to search within old labels and
   apply new labels
6. **Filters** — Note `gmail.modify` cannot create filters (needs
   `gmail.settings.basic` scope). Offer manual filter rules or re-auth.
   See `references/gmail-filter-scope.md`.

## Key Constraints (from the user)

- ADHD: low friction, out-of-sight=out-of-existence, visual triggers,
  forgiving design, 3-5 labels max
- No inbox zero — just contain the chaos
- 5 min/day max habit
- Calendar is read-only (API-enforced)
- Google Tasks for action items
- Archive backlog (4 years, ~10K messages) needs batch processing, not
  manual sorting
- No cron jobs — user handles the daily habit manually
- Delete operations require explicit approval

## Sample Label System

| Label | Color | Purpose |
|-------|-------|---------|
| Action | Red (#ac2b16) | IT tickets, help desk, things to do |
| Alerts | Yellow (#fad165) | System alerts (PaperCut, Zabbix, Securly) |
| Vendor | Green (#16a765) | Quotes, renewals, procurement |
| Admin | Blue (#4986e7) | Leadership memos, all-staff, policies |
| (auto-archive) | — | Newsletters, notifications, junk |