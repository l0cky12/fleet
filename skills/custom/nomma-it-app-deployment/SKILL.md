---
name: nomma-it-app-deployment
description: Push, deploy, or verify the NOMMA IT app on it.nomma.tech.
version: 1.0.0
metadata:
  hermes:
    tags: [nomma, deployment, ansible, docker, production]
---

# NOMMA IT App — Production Deployment

## What this is
The NOMMA IT app — an internal IT management tool (React 19 + Vite 7 + TypeScript client, Express server, PostgreSQL 16, Caddy reverse proxy with an **internal CA**). Production site: `it.nomma.tech`, target host **10.1.0.112**, docker-compose stack, Caddy host ports baked into `docker-compose.prod.yml` (`82:80` HTTP, `444:443` HTTPS).

## Repo layout (both halves matter)
- **App repo**: `/home/liam/Projects/nomma-it-app` — git remote `git@github-work:dcooper-rgb/nomma-it-app.git`, branch `master` tracks `origin/master`. `DEPLOY.md` is UPPERCASE (easy to miss — `read_file` fails on `DEPLOY.md`).
- **Deploy repo**: `/home/liam/Projects/NOMMA-SCRIPTS/ansible/nomma-it-app/` — the Ansible playbook that actually ships prod. This is the source of truth for the deploy mechanics.

## Deployment model (control-node rsync, NO git clone on target)
1. Install Docker if absent (`-e nomma_install_docker=true`).
2. `ansible.posix.synchronize` rsyncs **only new/changed** files from control-node source `/home/liam/Projects/nomma-it-app/` to remote staging `/home/liam/nomma-it-app/`. **`--delete` is NOT used.** Excludes `.git`, `node_modules`, `dist`, `.claude`, `.env*`, logs.
3. Copy staging → runtime `/home/docker/nomma-it-app/`; chown `docker:docker` recursively.
4. Render production `.env` (mode 0600) from vault-backed group_vars via `templates/env.j2`.
5. `down` → stop/remove stale legacy container `nomma-caddy-1` (absence tolerated) → `up -d --build`.
6. Wait for `200` on `http://127.0.0.1:82/api/health`.
7. Write deployed git HEAD to `/home/docker/nomma-it-app/.deployed-revision` (rollback pointer).

Since the deploy rsyncs the **working tree** (not a clone), it picks up uncommitted changes. The recorded revision is `git rev-parse HEAD` of the control-node checkout.

## Run / rollback commands
```bash
# from the deploy repo dir
ansible-playbook playbooks/deploy-nomma-it-app.yml \
  --vault-id default@~/.ansible/vault-password.txt
# dry-run first
ansible-playbook playbooks/deploy-nomma-it-app.yml --check \
  --vault-id default@~/.ansible/vault-password.txt
# rollback = checkout prior sha in app repo, re-run playbook
```

## LOCAL TEST deploy (homelab host, NOT prod) — see `references/local-test-deploy.md`
When Liam wants a quick test instance on the homelab host (10.2.1.136) instead of
prod, use `docker-compose.yml` BASE ONLY (no `docker-compose.prod.yml`, no Ansible,
no vault, no git/ssh changes, no deploy to 10.1.0.112). Health = `GET /api/health`,
mapping is host `443:3000`, and report the URL in the explicit `http://<host>:443`
form. **Pitfall:** a leftover `pgdata` volume makes the app crash-loop with
`password authentication failed for user "nomma"` because the `DATABASE_URL` password
is hardcoded in the compose file yet Postgres only sets it on a fresh volume — fix by
recreating the project's own `pgdata` volume and initializing with `POSTGRES_PASSWORD`
taken from that same `DATABASE_URL` (displays masked as `***`; verify via hash/length,
don't print). Full recipe in the reference.

### Fast deploy delta via tar (for local test iteration)

Once the initial compose stack is running on 10.2.1.136, deploy subsequent
changes without cloning the full repo each time. Compute the delta from the
phase branch, pack only changed files, ship via scp, and rebuild in place:

```bash
BRANCH=phase-1   # set to the current integration branch
git diff --name-only HEAD.."$BRANCH" > /tmp/deploy-files.txt
tar -czf /tmp/deploy-delta.tgz -T /tmp/deploy-files.txt
scp /tmp/deploy-delta.tgz liam@10.2.1.136:/tmp/
ssh liam@10.2.1.136 'cd ~/Projects/nomma-it-app && tar -xzf /tmp/deploy-delta.tgz && docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build'
```

The remote file name must match: `deploy-delta.tgz` on both scp and tar, not a
session-specific name. Set `BRANCH` to the actual integration branch.

See `ticket-implementation-pipeline.md` §"Fast deploy delta via tar" for the
full pattern and approval-gate pitfall.

### Deploy-urgency shortcut — freeze the review loop when the user says deploy

When the user says "deploy" / "stop iterating" / "ship what you have", do NOT
dispatch another review pass or fixer round. Deploy is the verification — it
proves the container compiles, starts, and serves traffic at the real endpoint.

**Decision rule:** only HIGH/CRITICAL review findings block deploy. LOW/minor
findings are documented as known issues in the completion report and fixed in a
later pass. The build+lint+test gates that already passed are sufficient evidence
for deploy-readiness against minor findings.

The user saying "deploy" is an explicit instruction to cut the iteration loop.
Honor it. Deploy what is verified, not what is perfectly polished.

### Preflight: check whether the desired branch is already live before rebuilding
Before building or redeploying, check the homelab host to avoid shipping the same
commit. The stack often stays running for days, and the user may ask for a branch
already deployed:

1. **SSH into the host** — first contact needs `-o StrictHostKeyChecking=accept-new`
   (fresh LXC, no known_hosts entry; plain `BatchMode=yes` fails 255).
2. **Check repo state on the remote** — `cd ~/Projects/nomma-it-app && git status -sb && git rev-parse HEAD`.
3. **Check deployed revision** — `cat /home/docker/nomma-it-app/.deployed-revision`
   (written by the Ansible playbook; absent when started manually via compose).
4. **Check stack state** — `docker compose ps -a` to see which compose files are
   in play (base only vs base+prod overlay).
5. **Verify served assets match** — if Caddy overlay is running, health requires
   `curl -sk --resolve it.nomma.tech:443:127.0.0.1 https://it.nomma.tech/api/health`
   (Caddy SNI; plain `https://127.0.0.1` fails). Fetch the page and match hashed
   `dist/assets/` names: `curl -sk https://it.nomma.tech/ | grep -oE 'assets/index-[A-Za-z0-9_-]+\\.(js|css)'`
6. **Report "already deployed" with evidence** — commit, health, matching hashes.

Teardown without data loss: `cd /home/docker/nomma-it-app && docker compose -f docker-compose.yml -f docker-compose.prod.yml down` (postgres `pgdata` volume intentionally never destroyed).

### Caddy overlay local deploy (hostname over HTTPS on the homelab host)
When Liam wants the app at a **hostname** over **HTTPS** (e.g. `https://it.nomma.tech`) on his
LAN — not the raw `http://<ip>:443` base-compose URL — bring up the **prod overlay locally**
(`docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build` with
`SITE_ADDRESS=it.nomma.tech`) so Caddy fronts it with internal TLS. Teardown with plain `down`
(NEVER `down -v`) so the local `pgdata` volume + applied migrations are reused. **Gotcha:** the
LAN resolver has no A-record for `it.nomma.tech`; the user resolves it to `10.2.1.136` on his own
PC — don't edit his DNS/hosts/A nsible-side. Full flow + verify commands:
`references/caddy-overlay-local-deploy.md`. To redeploy a LATER code change (e.g. a frontend
redesign) to the RUNNING local stack — rebuild in place via `up -d --build` with
`SITE_ADDRESS=it.nomma.tech`, preserving `pgdata`/`caddy_data` (never `down -v`) — and to
**prove the new client is actually served** (match the served HTML's hashed `dist/assets` names
against the current build; Vite hashes per build, so a stale asset means the redesign isn't live),
see `references/redeploy-running-stack.md`.

## CRITICAL — DB migrations auto-apply on startup
`server/index.ts` reads every `server/db/migrations/*.sql` and applies them **idempotently on app boot** (Postgres volumes skip `init.sql` on restart, so migrations are the real delta). **Every prod deploy runs schema (DDL) changes against live data.** This is expected but must be flagged: it's a prod-state mutation, not a file-only deploy. Current migration stream includes the app audit log, consumables, and app settings tables.

## SMTP reply-send — env vars needed for live reply

The ticket detail page now has a "Send reply" action that sends via SMTP (single relay
mailbox, NOT per-user Gmail OAuth — confirmed user decision). The endpoint returns a clear
503 error until these env vars are set:
- `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASS`, `SMTP_FROM`

For the **local test stack on 10.2.1.136**: add them to `docker-compose.yml`'s app service
`environment:` block or to a `.env` file in the repo root (compose reads it automatically).

For the **prod deploy (10.1.0.112)**: add them to the Ansible vault's group_vars so
`templates/env.j2` renders them into the production `.env`.

## Orphaned / parallel build states to check first
The repo frequently accumulates uncommitted WIP plus tested-but-unmerged redesign branches in isolated worktrees (e.g. `test/vista-redesign`, `test/forge-optimize` built by the `Vista`/`Forge` profiles; worktrees `nomma-it-app-forge`, `nomma-it-app-vista`). Before reporting "what's live" or pushing, run `git status -sb`, `git worktree list`, and `git log --oneline` so you give the user the real committed vs uncommitted vs unmerged picture.

## ORCHESTRATOR: preflight BEFORE dispatching a deploy agent
Never send a `devops-engineer`/deploy agent into a doomed run. Read-only verify these first (all cheap `cat`/`ls`/`git`/`ssh` probes):
1. **Host reachable** from the current box: `timeout 8 ssh -o StrictHostKeyChecking=accept-new -o BatchMode=yes liam@10.1.0.112 echo ok`. Use `accept-new` for first contact (fresh known_hosts entry); plain `BatchMode=yes` fails 255 on a new host. If this machine isn't on the NOMMA net, the deploy must run from a control node that can reach it — say so, don't attempt.
2. **Vault present**: `find <deploy-repo> -iname 'vault.yml'` (only `vault.example.yml` may exist). No real vault → playbook `pre_tasks` assert-fail (needs `nomma_session_secret`, `nomma_token_encryption_key`, `nomma_db_password` from group_vars vault). Only the user holds prod secrets.
3. **Inventory SSH user set**: `hosts.yml` often still says `ansible_user: CHANGE_ME`.
4. **Control-node tooling**: `rsync` (for `synchronize`) and the `ansible.posix` collection at `.ansible/collections/ansible_collections/ansible/posix` must be present.
5. **Flag the migration side-effect** to the user in the same breath as the deploy request — never let a prod DDL run be a surprise.
6. **SSH approval gate exhaustion.** Repeated SSH/SCP commands to the same host can deplete this session's approval budget. The gate blocks even after the user sends `/approve session` in chat. When a blocked command says "user has NOT consented," stop retrying and give the user the exact commands to run manually. The approval must be cleared in the terminal/TUI prompt, not via chat messages.

7. **TCORE-004 production auth gate blocks compose rebuild.** When the compose rebuild crash-loops with `Error: LOCAL_AUTH_*_PASSWORD contains a default/demo credential`, rotate ALL four env vars at once — the gate checks ADMIN, HELPDESK, USER, and SESSION_SECRET independently, but the error only reports one at a time:

   ```bash
   for v in LOCAL_AUTH_ADMIN_PASSWORD LOCAL_AUTH_HELPDESK_PASSWORD \
            LOCAL_AUTH_USER_PASSWORD LOCAL_SESSION_SECRET; do
     if grep -q "^$v=" .env; then
       NEW=$(openssl rand -base64 24)
       sed -i "s|^$v=.*|$v=$NEW|" .env
     fi
   done
   docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d
   ```

   Then re-check health. Do NOT attempt one-at-a-time rotation — the gate evaluates all passwords on every startup and will keep crashing after the first fix, faking a multi-step failure cycle.

The user (Liam) explicitly wants these blockers resolved on his side rather than guessing; classify deploy-blocking items as INPUT/ENVIRONMENT and hand them back, not as agents' failures.

## Push etiquette
When Liam says "push it", the flow is: build/test gate → stage app files only → ONE logical commit on `master` → push to `origin`. **Exclude** local tooling junk from the commit: `.claude/`, any `.env*`, and generated review reports that aren't app-owned. Route the commit+push to `backend-developer` (this repo is TypeScript/Node, NOT JVM — tell the agent the npm path may be profile-pinned and to use the repo's `node_modules`).

### Build/test gate is a HARD block — WIP may be genuinely incomplete
A failing build here is usually **incomplete features** (missing exports, unimplemented functions), not an env problem. The gate correctly withholds commit/push; never push a changeset that doesn't compile or breaks tests. Run from repo root via `node_modules` (npm may be profile-pinned) until green:
- `./node_modules/.bin/tsc -b` → exit 0 (typechecks server + client).
- `./node_modules/.bin/vite build` → exit 0; runs fast but the harness may flag it as a long-lived server, so run it `background=true` with `notify_on_complete`. The chunk-size warning (>500 kB) is expected, not an error.
- `./node_modules/.bin/vitest run` → ALL green: `Test Files N passed (N) / Tests M passed (M)`, exit 0.
- `./node_modules/.bin/eslint <changed-files>` → exit 0.
The gitignore already covers real env files (`.env`, `.env.*`) while keeping `.env.example` / `.env.production.example` tracked.

### Client frontend / design-system pass
For a scoped **visual redesign** of the client (`src/**` only — no server/DB/docker/env/route/behavior changes, zero git ops, leave edits in the working tree for a separate redeploy): the client uses semantic tokens in `src/index.css` + shared components (`PageHeader`, `Spinner`, `EmptyState`, `AppLayout`, `WorkflowShell`). See `references/client-design-system.md` for the token map, the cohesion rules (cards = `shadow-card`, inputs = `shadow-sm`), the test-safe surgical token-alignment technique, and the bin-based verification gates (`tsc -b` / `vite build` background / `vitest run`).

### Static design-vibes mockups (`.design-vibes/`, NOT part of the build)
Liam iterates on 4 HTML design mockups in `.design-vibes/` before the React client —
these are standalone, self-contained HTML (inline CSS, Inter + Space Grotesk, crest)
and are NEVER imported by the build, so `npm lint/build/test` don't cover them. The
vibes carry hard rules: USMC scarlet+gold school palette (NO indigo/violet/fuchsia/
emerald/teal) and neutral IT copy (NO military/JROTC theming — forbidden word list).
Render each page's light+dark PNGs with a throwaway Playwright venv pointed at the
system chromium via `executable_path`. Full recipe + palette + copy rules +
word-boundary grep pitfalls: `references/design-vibes-mockups.md`; re-runnable
renderer: `scripts/render_vibes.py`.

### If tests & schema disagree → shipped schema wins
When the **migration + init.sql + passing integration suite** all agree on one design but a couple of isolated unit tests encode a different one, those unit tests are stale spec-artifacts. Canonical = the shipped schema; **reconcile the stale tests**, don't rewrite the schema/migration to satisfy them. `init.sql`, `server/db/migrations/*`, and the runtime lib are frozen — never edited to force a test green. See `references/audit-log-schema-conflict.md` for the full worked example (audit-log Design A vs B) and the vitest `toHaveBeenCalledWith` / whitespace-normalization pitfalls.

### `github-work` SSH remote — push blocker procedure
`origin` is `git@github-work:dcooper-rgb/nomma-it-app.git`. If `~/.ssh/config` has no `Host github-work` alias (current state: only `github.com`, `home`, `*`), push fails with `ssh: Could not resolve hostname github-work / fatal: Could not read from remote repository` (exit 128). **Do NOT edit `~/.ssh/config`** — that needs separate user approval. Instead: commit locally, leave the commit in place, and report the exact error as a blocker (never fabricate a successful push). Confirm via `git ls-remote origin master` and report `git log -1`.

See `references/deploy-vars-and-migrations.md` for the key group_vars / env template facts.
See `references/branch-conventions.md` for branch layout (master, Dev, worktrees).
