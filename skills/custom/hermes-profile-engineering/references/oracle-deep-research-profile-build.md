# Oracle — deep-research profile build (session evidence)

Validated lean deep-research specialist profile. Supersedes the retired `deep-researcher`.
Model: `deepseek/deepseek-v4-flash` default + `deepseek-v4-pro` fallback via openrouter.
Reasoning: `low` default; `medium` escalated per-task for security/conflicting evidence (not a config default).

## Final config.yaml (serialized, verified on disk)

```yaml
model:
  default: deepseek/deepseek-v4-flash
  provider: openrouter
agent:
  max_turns: 60
  reasoning_effort: low
approvals:
  mode: manual
security:
  redact_secrets: true
  tirith_enabled: true
_config_version: 33
fallback_model:
  provider: openrouter
  model: deepseek/deepseek-v4-pro
platform_toolsets:
  cli:
    - clarify
    - memory
    - session_search
    - skills
    - web
mcp_servers:
  github:
    command: npx
    args:
      - -y
      - '@modelcontextprotocol/server-github'
    enabled: true
```

## Tool-selection rationale (what to exclude for a research profile)

Enabled (`web`, `skills`, `memory`, `session_search`, `clarify`) are the only channels the role
needs. Explicitly disabled: `terminal`, `file`, `browser`, `delegation`, `todo`, `cronjob`,
`code_execution`, `vision`, `image_gen`, `computer_use`, `x_search`. Disabling `terminal`/`file`
makes the "read-only, no edits" rule *structural* — the profile physically cannot write or run
commands, so approval mode is a second layer, not the only one.

## GitHub access decision

User explicitly prefers **GitHub MCP/API over browser automation** and over a terminal+`gh` CLI
path for repo analysis. Realized as the official GitHub MCP server (`@modelcontextprotocol/server-github`)
via npx, reading `GITHUB_TOKEN` from the profile's `.env`. No `terminal` toolset needed for GitHub work.

Decision trade-off to record: adding an MCP server costs plumbing (config + token env) but matches
the user's explicit "prefer GitHub MCP/API over browser automation" preference. When the user makes
that choice, honor it even though a terminal+`gh` path would be zero-setup.

## Secret provisioning pattern

- Copy `OPENROUTER_API_KEY` from a **known-working profile's** `.env` (orchestrator), not from global.
- Set `GITHUB_TOKEN` sourced from the existing `gh` CLI auth (`hosts.yml` under a working profile's
  home) — extract and append **without ever printing** the value (write via a small python script,
  verify with `sed 's/=.*/=<redacted>/'`).
- Never echo keys in output/logs. Leave the token value out of every report.
- Note: `hermes mcp` may auto-append an `env: GITHUB_TOKEN: GITHUB_TOKEN` self-reference that must be
  removed so the server relies on Hermes auto-sourcing the profile `.env`.

## Runtime validation (decisive vs config-only)

All of these passed for Oracle:
1. `hermes profile list` — profile present with correct model
2. `hermes config check -p oracle` — Config v33 ✓, `OPENROUTER_API_KEY` ✓
3. `hermes mcp list -p oracle` — `github` ✓ enabled
4. `hermes tools list -p oracle` — verify the exact enabled/disabled set (above)
5. `hermes skills list -p oracle` — exactly `web-research`, `github-resource-discovery`,
   `grounded-citations`
6. **Live smoke chat that exercises the MCP** — the only way to prove the GitHub MCP works at
   runtime. The npx/npm path (system npm broken due to `PREFIX` pointing at a profile home) is a
   *runtime* risk that no config check catches. A smoke query fetching repo metadata (full_name,
   license, `pushed_at`) and returning cited findings proved model + key + MCP end-to-end.

The smoke output also validated behavior: it detected a renamed repo, confirmed license from the
LICENSE file, reported `pushed_at`, inspected a signed commit, and explicitly split verified facts /
uncertainty with source links — all matching the intended SOUL.md behavior.

## SOUL.md essentials

READ-ONLY; prefer primary sources/official docs; verify versions, dates, maintenance, licensing,
security posture, limitations, conflicting evidence; GitHub inspection protocol (releases, activity
patterns, issue/PR ratios, maintainer responsiveness, dependency health, license, security
advisories, signs of abandonment or compromise — never judge by stars); three-way evidence triage
(verified facts / reasonable conclusions / uncertainty); concise structured comparisons; source
links required; memory discipline (save verification results, deprecated APIs, abandoned projects).

## Pitfall: profile-builder iteration budget truncates the report

The profile-builder (hephaestus) can **hit its `agent.max_turns` during the final response and exit
with an incomplete/truncated completion report**, while having actually built the profile correctly.
Do not treat a truncated builder report as failure, and do not treat its self-report as success
either. Independently read the profile's `config.yaml`, `SOUL.md`, `.env` key presence (redacted),
skills tree, and rerun the CLI checks + live MCP smoke chat yourself before marking the build complete.
