# NOMMA IT App — Deploy group_vars / env / migration facts

Verified 2026-08-07 by reading the Ansible deploy repo and app source (all values below are from the committed files, not guesses).

## Deploy repo key files
- `playbooks/deploy-nomma-it-app.yml` — the whole deploy (see SKILL.md flow).
- `inventory/hosts.yml` — `all > children > nomma_it_app > hosts > nomma-it-app`: `ansible_host: 10.1.0.112`, `ansible_user: CHANGE_ME` (**placeholder — must be set**), `ansible_become: true`.
- `inventory/group_vars/all/main.yml` — path layout:
  - `nomma_source_root: /home/liam/Projects/nomma-it-app` (control node)
  - `nomma_staging_root: /home/liam/nomma-it-app` (remote staging)
  - `nomma_app_root: /home/docker/nomma-it-app` (remote runtime)
  - `nomma_app_owner/group: docker`
- `inventory/group_vars/nomma_it_app/main.yml` — non-secret site config:
  - `nomma_site_address: it.nomma.tech`
  - caddy ports `82` (http) / `444` (https); health probe `http://127.0.0.1:82/api/health`
  - postgres db/user: `nomma`
  - `nomma_admin_emails: "dcooper@nomma.net,ldecareaux@nomma.net"`
  - snipe-it: `nomma_snipeit_url: https://inv.nomma.tech/`; VITE status IDs deployable=2, deployed=5, out_for_repair=9
  - dell env `sandbox`; cache enabled, sync 10 min
- `inventory/group_vars/nomma_it_app/vault.example.yml` → real secrets go in **`vault.yml`** (git-ignored). Only the example is committed. Absent vault = playbook fails.
- `templates/env.j2` — rendered to remote `.env` (0600). Key vars: SITE_ADDRESS, SESSION_SECRET, TOKEN_ENCRYPTION_KEY, POSTGRES_PASSWORD, LOCAL_AUTH_ENABLED=false, GOOGLE_CLIENT_ID/SECRET/CALLBACK, ADMIN_EMAILS, TECH_EMAILS, DEV_MOCK_GOOGLE=false, GOOGLE_ADMIN_EMAIL, GOOGLE_CUSTOMER_ID, GOOGLE_SA_KEY_TIER1/2/3, DEV_MOCK_SNIPEIT=false, SNIPEIT_URL/APIKEY, NODE_TLS_REJECT_UNAUTHORIZED=0, VITE_SNIPEIT_STATUS_*, DEV_MOCK_DELL=false, DELL_* block, CACHE_ENABLED, DEV_MOCK_ENTRA=false, ENTRA_TENANT_ID/CLIENT_ID/CLIENT_SECRET, ENTRA_USAGE_LOCATION=US.
- Vault password file used by the playbook: `~/.ansible/vault-password.txt`.

## Deferred-tool / control-node requirements (only needed on the box running Ansible)
- `ansible-galaxy collection install -r requirements.yml -p .ansible/collections --force` (pins `ansible.posix` — needed for `synchronize`).
- `rsync` installed on the control node.
- ansible_user must be able to `sudo` and write `/home/liam/nomma-it-app`.

## App startup migration behavior
`server/index.ts` (~line 193):
- Postgres volumes skip `init.sql` on later restarts, so migrations are the schema delta.
- It lists `server/db/migrations/*.sql`, applies each, logs `Applied N database migration(s)`.

## Current migration stream (as of 2026-08-07)
- `20260805_add_app_audit_log.sql` — app audit log (append-only; app exposes read APIs only). Mirrors `init.sql` DDL: `app_audit_log` BIGSERIAL PK, created_at, actor_role CHECK in (admin,tech,student), actor_identifier, action, workflow_id, outcome CHECK in (success,failure,partial), metadata JSONB, error_message; indexes on (created_at DESC,id DESC) and (actor_role,id DESC). Verified equivalent by `server/lib/auditPolicies.test.ts`.
- `20260806_add_consumables.sql`
- `20260807_add_app_settings.sql`

## Related app-side feature files seen in the WIP tree
`server/lib/auditLog.ts`, `auditLogger.ts`, `auditPolicies.ts`, `staffOffboarding.ts`; middleware `auditMutation.ts`, `csrf.ts`, `correlationId.ts`, `apiError.ts`; mock `entraData.ts`, `googleGroupData.ts`, `googleGroupHandlers.ts`; routes `audit-logs.ts`, `entra.ts`; client `src/lib/auditAccess.ts`, `groups.ts`, `workflowCatalog.ts`, pages `LogsPage.tsx`, workflows `MoveUserGroup.tsx`, `StaffOffboarding.tsx`.
