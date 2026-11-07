# NOMMA IT App — v1 baseline inventory

Condensed read-only inventory of v1 (as researched from the source tree). Use it to answer
feature questions, plan a rebuild, or verify parity without re-researching the whole tree.

## Stack (v1)
- Client: React 19 SPA, Vite 7, TypeScript 5.9 strict, Tailwind v4 via `@tailwindcss/vite`
  (single token file `src/index.css`), react-router-dom v7 data router. State = contexts
  (Auth, Branding, Theme, GoogleData, WorkflowPermissions, DashboardPreferences).
- Server: Express 5 run via `npx tsx` (no compiled server build), Postgres 16, sessions via
  connect-pg-simple; idempotent `.sql` migrations applied on boot (`schema_migrations` + advisory lock).
- Deploy: docker-compose base + prod overlay + Caddy internal CA (see main SKILL.md).

## Auth model
- Google OAuth (passport-google-oauth20) for the staff app; a SECOND strategy `google-support`
  for the public support portal, restricted to verified `hd=nomma.net` emails. Local dev
  accounts (`admin/tech/user @nomma.local`) exist only when `LOCAL_AUTH_ENABLED` and
  non-production; the production startup guard rejects default/demo credentials.
- Roles: `admin | tech | staff | student`. Env-seeded FIRST login
  (`ADMIN_EMAILS`/`TECH_EMAILS`/`STAFF_EMAILS`), DB-authoritative afterwards; role changes via
  Team page `PATCH /api/app-users/:id/role` (admin). Any unlisted Google user becomes `student`.
- Sessions in Postgres (30-day httpOnly cookie), double-submit CSRF (`x-csrf-token`); rate
  limits incl. guest intake (hashed IP + pepper, default 10/hour) and guest ticket-status
  tokens (TTL 72h default). Students blocked from guest intake (must ask staff).

## Data model shape (cleaned view)
- `users`, `session`, `app_settings` (key -> JSONB), `user_api_tokens` (encrypted per-user
  service tokens, AES-256-GCM with `TOKEN_ENCRYPTION_KEY`).
- `tickets`: public_ref (number formats year/date/increment + Luhn checksum, ticket hook),
  category, status (pending_triage / awaiting_approval / snoozed / ...), level-based priority
  (FK `ticket_levels` — the older impact/urgency SLA matrix is legacy-unread), queue/service,
  campus/building/room, answers JSONB, guest fields, sla_* columns legacy-unread.
- Related: `ticket_comments` (is_internal; attachments per comment), `ticket_attachments`,
  `ai_classifications`, `ai_drafts` (can push to Gmail drafts), `ticket_audit_log` (trigger),
  `ticket_asset_link`, `ticket_external_steps` (idempotent external-write recovery queue),
  teams/services(questions JSONB)/approvals(+mappings/events)/levels/calendars/closures
  (holiday feeds, proposals)/notifications(+attempts)/surveys/knowledge(+feedback).
- `device_repairs` (denormalized user refs — not FKs), `temp_laptop_loans` (partial unique
  prevents two active loans per serial), `printer_consumable_map` + `consumable_audit_log`
  (unbounded), `api_cache` + `cache_sync_log`, `user_dashboards` (ONE widget JSONB per user).
- Known debt: duplicate same-number migrations sort alphabetically (fragile ordering);
  `VITE_SNIPEIT_STATUS_*` config-as-build-args; OU->Entra group map hard-coded in code;
  `NODE_TLS_REJECT_UNAUTHORIZED=0` global TLS bypass (scope per-client in v2).

## Feature surface (staff rail)
Dashboard, Tickets, Knowledge, Report, Workflows, Assets, Users, Team, Settings.
- Ticketing: queue (URL-expressed views, filter chips, 9-column table, summary figures,
  mobile card view), detail (conversation, notes toggle default OFF, per-message
  attachments, level/queue/assignee/status transitions, Snooze presets + Wake, approval
  request/decide with reminder+escalation, AI re-classify, AI reply draft -> Gmail draft or
  SMTP, knowledge suggestions with feedback, linked Snipe-IT assets + history,
  external-step reconciliation + retry, CSV export, digest preview + Gmail digest draft).
- Settings/tickets (admin): general (brand/sender/notification grid/notes/ticket hook/number
  format/guest limits), locations (campuses/buildings/rooms, CSV import), calendars (multiple,
  timezone, office hours, closures, one iCal or Google holiday feed per calendar, proposals),
  services & queues (+ per-service question editor; form builder at `/submit/edit/:code`),
  approvals mappings. Settings/sync (Google+Entra creds, test buttons, stored-wins-over-env),
  settings/ai (openrouter default / claude-cli / codex-cli, threshold, test), demo-data,
  workflow-permissions, branding, appearance.
- AI triage: auto-classify new tickets; confidence threshold routes to human review;
  suggested priority/reply/hints stored.
- Support portal (public): intent cards regex-matched to services, /submit built from
  admin-defined questions (campus/building/room picker, honeypot, guest name+email
  rate-limited, staff sign-in), My Tickets + 1-5 survey after resolution, guest status page.
- Student (cadet): limited workflows (temp checkout/checkin, permanent assignment), limited
  Assets/Users reads, cannot file tickets.

## Workflows (src/workflows, WorkflowShell; admin gates role per workflow)
Temp Laptop Check-Out; Temp Laptop Check-In; New Asset Assignment – Cadet; Asset Swap;
Asset Repair (components, accidental vs defective, fees, Dell detection, Dell TechDirect
parts dispatch, replacement asset, RepairCheckin); New Cadet Onboarding; New Staff
Onboarding (Snipe-IT + Google + Entra OU->group); Cadet Offboarding; Bulk Onboarding via
CSV (CARD ONLY — never implemented); Consumables Check-Out; Consumables Check-In.
(v2 confirmed additions: Staff Offboarding workflow; implement Bulk CSV for real.)

## Integrations
- Google Workspace: OAuth login x2; Admin SDK tiered service accounts (tier1 admin can be
  GUI-stored and beats env, tier2 tech, tier3 student/staff) for users list/get/create/update/
  suspend/unsuspend/resetPassword/aliases, org units, ChromeOS devices (list/action/move-OU);
  Drive knowledge indexing; Gmail draft-only replies (gmail.compose + delegated sender);
  Sheets allow-listed (`SHEETS_ALLOWED_IDS`, currently unused/dead).
- Snipe-IT (inv.nomma.tech): hardware list/get/byserial, checkout/checkin, patch status,
  users list/create, licenses, activity; per-user encrypted key OR server-wide
  `SNIPEIT_API_KEY`; background full-sync to api_cache (default 10 min) + admin sync; DEV
  mock layer + seed data.
- Microsoft Entra (Graph): staff provisioning (create user, usage location, OU->group add,
  User.ReadWrite.All + GroupMember.ReadWrite.All), each step idempotent via
  `ticket_external_steps` with retry.
- Dell TechDirect self-dispatch: OAuth client_credentials register flow, sandbox/prod
  gateways, inquiries single/bulk, dispatches, parts/components catalogs, cases
  create/notes/close, 4-step chunked attachment upload.
- Notifications: SMTP queue with in-process 60s worker (snooze wake, overdue + once-per-day
  email, approval reminders/escalation, notification delivery SKIP LOCKED, knowledge
  re-index, per-calendar feed sync). No Redis, no in-container cron.

## Known gaps / v2-relevant
- Unimplemented stubs: inbound email ("email_in" source exists, ingestEmail is a TODO -
  v2 must prove the sender), Bulk CSV onboarding card, CONTEXT-doc'd bulk actions (no code),
  Sheets client dead.
- v2 confirmed direction (user decisions): parity rewrite on React 19 + Vite + TS / Hono +
  Drizzle / Postgres 16, fresh empty DB, modern redesign (NOMMA scarlet+gold, light+dark),
  cross-system asset search (Snipe-IT / Google Admin / Intune) and user search (Google Admin
  / Entra) with read + limited writes (reset/suspend/unlock), saved ticket views + bulk
  actions, in-app notification inbox, multi/shared dashboards, inbound email ingestion,
  AI kept and expanded (KB answers from Drive knowledge).
