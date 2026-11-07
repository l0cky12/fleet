# Audit-log schema conflict: Design A vs Design B (resolved)

## The conflict (Aug 2026)
The role-based audit-log feature had **two mutually exclusive schemas**.

- **Design A — SHIPPED / canonical.** Lives in `server/db/init.sql`, migration
  `server/db/migrations/20260805_add_app_audit_log.sql`, and runtime
  `server/lib/auditLogger.ts`:
  - `id BIGSERIAL PRIMARY KEY`, `actor_role` + `actor_identifier` (TEXT),
    `action TEXT NOT NULL` (free-form), `workflow_id TEXT NOT NULL`,
    `outcome IN ('success','failure','partial')`, `metadata JSONB`,
    `error_message TEXT`.
  - `writeAuditEvent({ actorRole, actorIdentifier, action, workflowId,
    outcome, metadata?, errorMessage? })` → 7-column insert; returns `void`.
  - **Backed by the 34-test `auditIntegration.test.ts` suite (all passing)** and
    is the table that already exists in production.

- **Design B — only in 2 stale UNIT tests.**
  - `id UUID DEFAULT gen_random_uuid()` + `pgcrypto`, `actor_id UUID`,
    slug-regex `action`, nullable `workflow_id`, `metadata CHECK`,
    `outcome IN ('success','failure')` (drops `partial`), `error_info`.
  - `writeAuditEvent({ actor:{id,role,email}, ... })` → 8-column insert
    (writer would reference a non-existent `actor_id` column).

## Root cause / tell
The two failing unit tests (`server/lib/auditPolicies.test.ts` equivalence
test + `server/lib/auditLogger.test.ts`) were written as the ORIGINAL feature
spec (Design B), but the implementation shipped the simpler **Design A**, and
the tests were never reconciled. When a feature's **migration + init.sql +
passing integration suite** all agree on one design and only a couple of
isolated unit tests demand a different one, the isolated tests are stale
spec-artifacts — not evidence of the intended design.

## Resolution rule (applies repo-wide)
- **Canonical = shipped schema + migration + passing integration suite.**
- Reconcile the stale UNIT tests to the live schema (update the asserted DDL
  fragments / call signature / return type). Do NOT rewrite the schema or
  migration to satisfy dead tests — that means altering prod data for no reason.
- Keep each reconciled test's PURPOSE: the equivalence guard must still prove
  `init.sql` and the migration carry MATCHING (now Design A) audit DDL (handle
  whitespace/format differences between the two files before the contains
  check); the `writeAuditEvent` test must still prove a parameterized,
  credential-sanitized insert against the real signature.
- Hard constraints that held: `init.sql`, `server/db/migrations/*`, and
  `server/lib/auditLogger.ts` are FROZEN — never edited to satisfy a test. No
  `// @ts-ignore`, `any`, `.skip`, `.only`, `.todo` to force green.

## Verification gate for "canonical vs stale" judgment
1. Read the migration + init.sql: does the table already exist / match one design?
2. Run the integration suite for the feature: which design does it exercise?
3. If migration + init.sql + integration all agree → that design wins; the
   holdout unit tests are stale → reconcile them.
4. Only consider adopting the OTHER design if it is a real product decision the
   user makes explicitly (and it would require a NEW migration altering the
   existing prod table + rewriting writeAuditEvent + the integration suite).

## How this surfaced in the gate
`npm run build` failing (exit 2, missing exports like `workflowCatalog` /
`isWorkflowId` / `WorkflowId`, `listEntraGroups` not implemented, `tsx` not in
`dependencies`) is a sign the WIP is **genuinely incomplete**, not an env issue.
The build+test gate correctly withholds the commit/push until green; do not
push a changeset that doesn't compile or breaks tests. The full completion pass
took the suite from 23 failing → 2 failing / 174 passing before the two stale
Design-B unit tests were reconciled.

## Reconciliation mechanics (what the fix actually looked like)

**auditPolicies.test.ts — equivalence guard.** init.sql pads column names to
align values (`id               BIGSERIAL PRIMARY KEY,`) while the migration
aligns differently, so raw `toContain(fragment)` can't be shared verbatim
across both. Normalize BOTH files before the fragment loop — the guard is
about identical DDL, not cosmetic formatting:

```ts
const normalize = (sql: string) => sql.replace(/\s+/g, " ").trim();
const initSql = normalize(init);
const migrationSql = normalize(migration);
for (const fragment of [ /* Design A DDL fragments */ ]) {
  expect(initSql).toContain(fragment);
  expect(migrationSql).toContain(fragment);
}
```

The exact Design A fragment list that proves the two sources match (keep this
correct if you ever touch the guard):
`CREATE TABLE IF NOT EXISTS app_audit_log`, `id BIGSERIAL PRIMARY KEY`,
`created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()`,
`actor_role TEXT NOT NULL CHECK (actor_role IN ('admin', 'tech', 'student'))`,
`actor_identifier TEXT NOT NULL`, `action TEXT NOT NULL`,
`workflow_id TEXT NOT NULL`,
`outcome TEXT NOT NULL CHECK (outcome IN ('success', 'failure', 'partial'))`,
`metadata JSONB NOT NULL DEFAULT '{}'::jsonb`, `error_message TEXT`,
`CREATE INDEX IF NOT EXISTS idx_app_audit_log_created ON app_audit_log (created_at DESC, id DESC)`,
`CREATE INDEX IF NOT EXISTS idx_app_audit_log_role_id ON app_audit_log (actor_role, id DESC)`.
(B-drop: `pgcrypto`, `gen_random_uuid`, `actor_id`, orphaned index
`idx_app_audit_log_actor_role_created` / `idx_app_audit_log_workflow_created`,
`error_info`, `jsonb_typeof` CHECK, slug-regex action, 2-value outcome.)

**auditLogger.test.ts — vitest `toHaveBeenCalledWith` pitfalls (repo-wide, bite
hard):**
- **Never put TWO `toHaveBeenCalledWith` assertions on the same mock for one
  call.** The mock was invoked once, so the 2nd assertion can never match a
  different argument shape → spurious failure. Fold everything into a single
  assertion.
- **The SQL regex must allow optional whitespace** around tokens: the real
  `writeAuditEvent` emits `VALUES ($1, $2, $3 …)` with spaces after commas, so
  `/VALUES\s*\(\$1,\$2,…/` (no `\s*`) fails. Use one robust regex covering
  `INSERT INTO app_audit_log\s+\(…columns…\)\s*VALUES\s*\(\$1,\s*\$2,\s*\$3,\s*\$4,\s*\$5,\s*\$6::jsonb,\s*\$7\)` —
  that single match proves columns + parameterization + placeholder count.
- `writeAuditEvent` calls `isWorkflowId(event.workflowId)`, so the test's
  `workflowId` must be a real member of the 12-ID catalog in
  `server/shared/workflowCatalog.ts` (use `device-repair`).
- `sanitizeAuditMetadata` only keeps keys in `SAFE_METADATA_KEYS`
  (`asset_tag, cadet_username, device_serial, loan_id, resource_id, route,
  subsystem, target_role`) — `serial`, `token`, `nested` are all dropped, so a
  sanitization test must use a safe key (e.g. `device_serial`). `errorMessage`
  redaction: `access_token=abc123` → `access_token=[REDACTED]`. Return type is
  `Promise<void>`, so assert `.resolves.toBeUndefined()`.

## Outcome (this pass)
Reconciled both files → full suite **176/176 passing (21 files), 0 failing**;
`tsc -b` exit 0; `vite build` exit 0 (`✓ built in …s`). Committed on `master`
as **e5137f8** (`.claude/`, `docs/security-audit-report.md`, and env files
excluded). Push to `origin` (git@github-work:…) BLOCKED because ~/.ssh/config
has NO `Host github-work` alias → `ssh: Could not resolve hostname
github-work` / `fatal: Could not read from remote repository` (exit 128).
Per policy, ~/.ssh/config was NOT edited (needs separate user approval); the
local commit was left in place for review.
