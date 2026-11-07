---
name: nomma-nightly-audit-cron
description: Use when operating the nomma-nightly-audit cron job.
version: 1.0.0
---

# nomma-nightly-audit cron

Job `f27dda366e3e`, schedule `0 5 * * *` (= 00:00 America/Chicago), deliver `discord`, continuity on. Audits fork `ldecareaux/nomma-it-app` (parent `dcooper-rgb/nomma-it-app`, private) nightly, max 1 PR/day, 2h wall cap written into the prompt.

## Auth
- gh at `~/.local/bin/gh` (2.101.0, tarball — no root on this LXC; apt fails). Accounts: `ldecareaux` (active) + `l0cky12` in `~/.config/gh/hosts.yml` (profile-home redir). ONLY `ldecareaux` can see the fork; `dcooper-rgb` 404s both accounts.
- Fork has issues DISABLED — no issue-fallback for risky findings; the prompt falls back to report-only.
- Fork sync-first each run: `gh api repos/ldecareaux/nomma-it-app/merge-upstream -f branch=Dev`.

## Cron-engine pitfalls (learned 2026-09-25)
- `cronjob_manage create` prompt is scanned for threat patterns: `rm -rf` anywhere in the prompt is BLOCKED (`destructive_root_rm`). Use unique timestamped dirs (`/tmp/x-$(date +%s)`) instead of rm.
- `deliver: origin` from a WebUI session fails: "unknown platform 'webui'" — same failure as the blog-draft job. Use `discord` (connected) or `local`.
- A manual `action=run` fired while the orchestrator turn ends returns "outcome unknown"; evidence = clone dirs in /tmp + `last_run_at/last_status` via `cronjob_manage list` + `gh pr list` on the fork.
- `cronjob_manage` reports `gateway_running: false`: saved jobs do NOT fire on schedule until the gateway is started from a working shell on the gateway host (orchestrator profile venv is broken: ModuleNotFoundError hermes_cli).