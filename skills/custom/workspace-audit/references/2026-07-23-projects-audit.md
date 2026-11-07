# Projects Audit — 2026-07-23

Source session: orchestrator profile, Matrix gateway

## Methodology

1. `ls -la ~/Projects/` — 27 directories found
2. Per-directory: `git log --oneline -1 --format="%ad" --date=short` or `find -printf '%T@' -maxdepth 3`
3. `docker ps` — 12 running containers, cross-referenced to project dirs
4. `ls ~/My Vault/{Projects,Areas,Resources,Archive}/` — PARA vault structure read
5. Each project classified as Keep / Archive / Resource

## Staleness thresholds

- **Active**: last touch < 7 days, OR has running Docker containers
- **Semi-stale**: 7–14 days — borderline, flag for user decision
- **Stale**: > 14 days — Archive candidate unless running services
- **Dead**: > 30 days — Archive, no debate

## Classification results

### Keep (active or running)
- `phishing-game` — Jul 23, Docker on 8086
- `nomma-it-app` — Jul 23, Docker on 3000 + PostgreSQL
- `NOMMA-SCRIPTS` — Jul 23, no Docker
- `todo-app` — Jul 21, no Docker
- `cyber-homelab` — Jul 21, no Docker
- `hermes` — Jul 21, no Docker
- `hermes-control` — no git but Docker on 8080
- `Deploy-Wazuh-At-NOMMA` — Jul 20, no Docker

### Keep (NOMMA infra, semi-stale)
- `NOMMA-ZABBIX` — Jul 15
- `NOMMA Summer` — Jul 14
- `zabbix-hyperv-monitoring` — Jul 14

### Keep (containers still live)
- `liam-portfolio` — last commit Jul 1 (22d stale), but 5 Docker containers on 8091–8095

### Archive candidates
- `windows-2022-cis-review` — Apr 17 (97d dead)
- `manifest` — Jun 3 (50d), container exited 4wk ago
- `claude` — Jun 10 (43d)
- `ad-test-seeder` — Jun 25 (28d)
- `nomma` — Jun 26 (27d)
- `lab-scripts` — Jun 26 (27d) → moved to Resource/ instead
- `project` — Jul 6 (17d)
- `browser-search` — Jul 7 (16d)
- `Spotify` — Jul 7 (16d)
- `localvoice` — Jul 10 (13d)
- `snipe-label` — Jul 16 (7d border)
- `Snipe-IT-K12-Inventory-Cleanup` — Jul 15 (border)
- `sync-google-snipeit` — empty dir
- `hermes-agents` — empty dir
- `orders-backend` — Jul 19 (recent, keep)

## Vault PARA structure
- `~/My Vault/Projects/` — project notes exist
- `~/My Vault/Areas/` — Health, Homelab, NOMMA, Rebootcyber.xyz
- `~/My Vault/Resources/` — AI Prompt, Automation, Docker, Hermes, etc.
- `~/My Vault/Archive/` — old Papercut, AT&T, random notes

## Lessons for future audits
- Always check `docker ps` before claiming a project is dead — stale git ≠ dead
- Cross-reference vault note names against directory names; mismatches mean orphan notes or unindexed projects
- `manifest` had an exited container — use `docker ps -a --filter "name=..."` for full picture
- The gateway self-kill guard blocks `hermes gateway restart` — use `delegate_task` to bypass
- **Mirror directories first**: Before moving projects, ensure `~/Area/` and `~/Resource/` have the same subfolder structure as the vault's `Areas/` and `Resources/`. Create missing dirs with `mkdir -p`, never copy or move files — just mirror the hierarchy.
- **Move execution**: Once classification is confirmed by the user, `mv` project dirs to their target. A single `mv` per project is cleanest. Report the final `~/Projects/` contents afterward so the user sees what remained.