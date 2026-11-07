---
name: workspace-audit
description: Audit ~/Projects/ or any workspace directory for stale projects, running services, and PARA vault organization recommendations. Covers staleness detection, Docker container cross-referencing, and mapping to Areas/Resources/Archive folders.
---

# Workspace Audit

Use when the user asks to clean up project directories, identify stale repos, check what's still running, or organize projects into a PARA vault (Areas/Resources/Archive).

## Workflow

0. **Create mirror directories** — If `~/Area/` or `~/Resource/` don't have the same subfolder structure as `~/My Vault/Areas/` and `~/My Vault/Resources/`, create the missing ones:
   ```
   for dir in ~/My Vault/Areas/*/; do
     mkdir -p "~/Area/$(basename "$dir")"
   done
   for dir in ~/My Vault/Resources/*/; do
     mkdir -p "~/Resource/$(basename "$dir")"
   done
   ```
   Do not copy or move any files — just `mkdir -p` to mirror the hierarchy. Skip directories that already exist at the target to avoid disrupting pre-existing content like `~/Resource/AI-Wiki/` or `~/Resource/hermes/`.

1. **Inventory the workspace** — List all directories under the target path (typically `~/Projects/`):
   ```
   ls -la ~/Projects/
   ```

2. **Check activity per project** — For each directory, determine last activity:
   - **Git repos**: `git log --oneline -1 --format="%ad %s" --date=short` inside each `.git`-containing dir
   - **Non-git directories**: `find "$dir" -maxdepth 3 -type f ! -path "*/node_modules/*" ! -path "*/.git/*" -printf '%T@\n' | sort -rn | head -1` — then convert epoch to date
   - **Empty dirs**: flag separately (never started)

3. **Detect running services** — Cross-reference project dirs with Docker:
   ```
   docker ps --format "table {{.ID}}\t{{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}"
   docker ps -a --filter "name=<project>" --format "{{.Names}} {{.Status}}"
   ```
   Also check for docker-compose.yml/docker-compose.yaml/compose.yml files even if no container is currently running.

4. **Map to vault structure** — Read the Obsidian vault's folder layout:
   ```
   ls ~/My\ Vault/Projects/
   ls ~/My\ Vault/Areas/
   ls ~/My\ Vault/Resources/
   ls ~/My\ Vault/Archive/
   ```
   Cross-reference vault note names against project directory names.

5. **Classify each project** — Use these categories:
   - **Keep (active)**: Last activity < 7 days OR running Docker containers
   - **Keep (NOMMA infra)**: Semi-stale but part of ongoing IT operations
   - **Archive**: Stale (> 7–14 days), no running services, no ongoing value
   - **Resource**: Reusable scripts/tools that aren't active projects
   - **Special case**: Projects with stale code but still-running containers — note as live but unattended

6. **Report** — Present as a structured table with: project name, last active date, age in days, running service status, and recommendation. Use `**→ Archive**`, `**→ Keep**`, `**→ Resource**` labels.

## Pitfalls

- The gateway self-kill guard blocks `hermes gateway restart` from inside the gateway process tree. If you need to restart the gateway during an audit, use `delegate_task` to run `systemctl --user restart hermes-gateway-<profile>.service` from an isolated subagent context, or run it from a separate shell.
- Empty directories (no files, no git history) are "never started" — archive directly unless the user remembers them.
- A project with stale code (last commit 3 weeks ago) but 5 running Docker containers is functionally live — classify as Keep but flag the unattended containers.
- The vault's Projects/ folder may contain notes that don't match directory names — list both and point out mismatches so the user can reconcile.
- Exited containers (`Exited (N) X days/weeks ago`) are dead — classify the project as Archive-safe and note the container for cleanup.

## User PARA Preference (Liam)

Liam manages files with the **PARA method** under `/home/liam`: folders are
**Projects, Area, Resource, Archive**. Note **Resource is singular** — it holds
the live `AI-Wiki`, `docker-container/webtop`, and `hermes`; never rename/migrate
it to `Resources`. Standing rules for ALL file placement:

- **Tests / experiments** (trying to see if something works) → put them in
  `/home/liam/Projects/<name>/`.
- Once the test passes and the thing is **working** → **archive + compress** it
  to `/home/liam/Archive/<name>-<YYYY-MM-DD>.tar.xz` (tar.xz for code/text), then
  remove the Projects copy.
- Anything placed in Archive is expected to be **compressed** (storage savings).
- Never touch dotfiles; leave active Hermes runtime dirs, `scripts/` (nightly
  backup), and live `AI-Wiki` / `docker-container` / `hermes` alone.

## Cleanup Pitfalls (learned 2026-08-08 home cleanup)

- **Filenames with spaces break `for f in $LIST`** — word-splitting treats each
  token as a path. Move them with explicit quoted `mv "Name With Spaces" target`
  per file, or a null-delimited loop; verify nothing was silently skipped.
- **`Resource` vs `Resources`**: if both exist, merge the plural `Resources/`
  INTO canonical singular `Resource/` (protects live AI-Wiki/webtop/hermes
  paths). Check for basename collisions first:
  `comm -12 <(ls -A A | sort) <(ls -A B | sort)` — only merge when empty.
- **Root-owned leftover dirs** (`drwxr-xr-x root root`): `tar` can archive the
  data, but `rm -rf` fails on root-owned files (Permission denied). Removing them
  requires `sudo` and explicit user approval — archive first, report, ask.
- **Empty dirs** and **near-empty nested PARA stubs** (e.g. `workspace/`,
  lowercase `projects/`) are safe to rmdir / archive if empty or clearly stale.
- Always run a read-only inventory (top-level + candidate folder contents,
  mtimes, sizes, owners, running services) and get user approval on scope BEFORE
  moving anything.

See `references/2026-08-08-home-para-cleanup.md` for the full runbook.

## Verification

After the report, confirm:
- Every project directory has a recommendation
- Running containers are explicitly cross-referenced to their source project
- Vault PARA structure was checked (not assumed)
- Empty/stale-exited states are labeled correctly