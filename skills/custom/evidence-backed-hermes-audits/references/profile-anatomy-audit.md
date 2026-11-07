# Single-profile anatomy audit

Use this reference when the user wants to understand one Hermes profile: what it does, how to invoke it, what tools and skills it has, what it may change, and whether its declared routing matches the live installation.

## Read-only source order

Inspect in this order so identity claims are understood before runtime details:

1. `$HERMES_HOME/SOUL.md`
2. `$HERMES_HOME/profile.yaml`
3. `$HERMES_HOME/config.yaml`
4. Every discovered `$HERMES_HOME/skills/**/SKILL.md`
5. `$HERMES_HOME/logs/process-results/*.json` and `$HERMES_HOME/logs/mcp-stderr.log` (identity cross-check and server startup evidence)
6. Current official Hermes docs, beginning with `https://hermes-agent.nousresearch.com/docs/llms.txt`
7. Narrow read-only CLI evidence such as `hermes profile show <name>`, `hermes -p <name> skills list`, `hermes profile list`, `hermes --help`, and `hermes chat --help`

Do not hardcode the skill list. Enumerate it each time.

## Explicit exclusion boundary

Before inspection, name excluded sources. Typical exclusions are `.env`, `auth.json`, token and credential files, logs, memories, caches, session databases, snapshots, and gateway transcripts. Do not use a broad diagnostic command when it may internally consult a source the user explicitly excluded. Prefer narrow commands whose evidence scope is clear.

A command can be read-only yet still violate the evidence boundary. For example, a package-runner lookup such as `npx <package> --version` can download a package or mutate the package cache. In a strict read-only audit, use non-mutating executable lookup only. Treat an absent executable in the auditor environment as a narrow observation, not proof about every profile-specific environment.

If an auditor or delegated specialist accesses a prohibited source:

1. Reject every claim derived from that source.
2. Re-gather the needed fact from an allowed file or narrow command.
3. State the boundary violation and that tainted evidence was excluded.
4. Never claim the audit was perfectly compliant.

## Capability status model

Never collapse configuration into operation. Report each tool, CLI, provider, or MCP using these separate states:

| State | Meaning |
|---|---|
| Declared | Mentioned in SOUL.md or a skill |
| Configured | Present and enabled in config |
| Executable present | A non-mutating lookup found its command in the audited environment |
| Authenticated | Auth state was directly verified without revealing secrets |
| Reachable | Connection or discovery completed successfully |
| Exercised | A representative operation actually succeeded |

If the audit forbids launching the profile or reading auth state, leave the later states `UNVERIFIED`.

## Cross-checks that catch stale profiles

- Compare handoff profiles named in `SOUL.md` with `hermes profile list`. An installed profile can still be prohibited by current SOUL policy, so report both facts.
- Compare model and provider names in SOUL routing prose with `config.yaml`. Volatile model names and executable recipes are usually better placed in skills or config than durable identity.
- Compare tool strategy prose with configured toolsets and MCPs. A named capability such as semantic search may depend on an MCP whose runtime status is still unverified.
- Compare general edit authority in SOUL.md with mode-specific skills. A validation skill may be report-only even when the profile normally edits documentation.
- **State that profiles isolate Hermes state, not filesystem permissions.** Behavioral file limits are policy unless a sandbox backend enforces them.
- **Compare SOUL.md role claims with `logs/process-results/*.json` content.** A claimed "backend-only" profile that has recorded frontend builds (vite build, node/npm UI toolchains) needs either an amended identity or routing fix. The process-results directory captures every terminal command a profile actually executed.
- **Verify model IDs against the provider's live model list.** A model string in `config.yaml` that was valid at profile creation may now be a renamed alias or a removed release. Check live: for OpenRouter, `curl -s https://openrouter.ai/api/v1/models | python3 -c "import json,sys; ids=[m['id'] for m in json.load(sys.stdin)['data']]; print([i for i in ids if <partial-model-name> in i])"`. Distinguish unversioned aliases (point to latest) from pinned releases (may go stale). Flag fallback models that are the same tier as the default — the fallback should be a meaningful upgrade for quality or capacity, not a symmetric swap.
- **Check every path reference in config.yaml and .env for actual existence on disk.** For each `command` under `mcp_servers`, each `cli_path`, 'CLAUDE_CONFIG_DIR', and any HOME-relative path the config references, run `ls` or `test -e` against the filesystem. A configured path to a nonexistent directory or binary is a dead capability regardless of what config.yaml claims. For .env references that point outside the profile's own directory, report as a cross-profile coupling defect even when the path exists.
- **Measure skill directory sizes and flag bloat in a single-domain worker.** Run `du -b $HERMES_HOME/skills/* | sort -n`. Any skill directory > 50 KB in a specialist worker profile warrants inspection — it is likely reference docs, agent-orchestration toolkits, or vendored libraries that belong elsewhere. A 123 KB agent-orchestration skill in a "does not act as any other agent" profile is misclassification, not depth.
- **Detect SOUL-to-skills rule duplication.** Grep SOUL.md's rule sentences (validation, security, error-handling, idempotency, expand/contract migration) against each skill's SKILL.md. Where a skill restates the same standard verbatim, flag it: SOUL.md is always loaded and is the source of truth for standards; skill copies silently diverge on edit. Skills should carry procedure (ordering, handoff targets, decision sequence) and pitfalls, not restate quality rules.
- **Check .env–config.yaml variable drift for the same parameter.** Compare env var names and values against their config.yaml equivalents (e.g. `BUZZ_ALLOW_ALL_USERS` in .env vs `buzz.extra.allow_all_users` in config.yaml, or `BUZZ_RELAY_URL` vs `buzz.extra.relay_url`). Also check whether the env-var name in `.env` matches what the consuming server or CLI actually reads — e.g. a docker MCP server that expects `GITHUB_PERSONAL_ACCESS_TOKEN` will not pick up a variable named `GITHUB_TOKEN`. When a disabled feature's two stores disagree, re-sync to the safe value before the feature is ever re-enabled.
- **Check every community `npx @modelcontextprotocol/server-*` MCP server for deprecation.** The `@modelcontextprotocol/server-github` package is deprecated in favor of the official `ghcr.io/github/github-mcp-server` docker image. Search GitHub releases or the package's npm page for deprecation notices before assuming a community server is current. A swapped server also changes the env-var interface: `-e GITHUB_PERSONAL_ACCESS_TOKEN` (docker) vs the old `GITHUB_TOKEN` convention — verify both `.env` and `config.yaml args` are aligned with the new server's contract. Pull and verify the new image (`docker pull` + `--help`) to confirm it is runnable before editing config.
- **Check `backups/config/` for permission mode drift** across all backup versions — not just the latest. A single old backup left world-readable after tightening the rest is an exposure gap.
- **Check `mcp_servers.command`/`args` for absolute paths into other profiles' directories.** A binary path like `/home/liam/.hermes/profiles/orchestrator/home/.local/bin/codebase-memory-mcp` makes the audited profile dependent on the orchestrator's toolchain — a coupling defect that violates profile isolation.

## Specialist acceptance gate

A large audit report is an exact deliverable. Before accepting a specialist's self-report, inspect the returned report itself:

- every requested section exists;
- the requested number and categories of examples are present;
- local claims have path and line evidence;
- Hermes behavior claims cite current official docs;
- commands are exact and free of spelling corruption;
- configured, installed, authenticated, reachable, and tested are not conflated;
- forbidden-source claims are absent;
- limitations and unverified items remain explicit.

Request a targeted revision when any item fails. Name the missing sections and the tainted or unsupported claims. Do not rerun the whole audit or silently repair major omissions during synthesis.

## Recommended report shape

1. Plain-language verdict
2. Identity and owned work
3. Authority bounds
4. Direct versus delegated routing
5. Model, provider, security, and approval configuration
6. Built-in toolsets and MCP status matrix — include a "model-ID provenance" row (pinned release vs unversioned alias, verified against live provider model list) and a "path liveness" row for every command/cli_path/config-dir reference; these sit alongside the existing Declared/Configured/Executable-present/Authenticated/Reachable/Exercised status columns
7. Skill inventory with source line citations
8. Prerequisites and exact launch commands
9. Reusable request template and realistic examples
10. When not to use the profile
11. Contradictions, stale claims, and unverified capability
12. SOUL.md placement assessment
13. Safe workflow and one-screen quick-reference card
14. Read-only verification statement

Use `[FACT]`, `[INFERENCE]`, `[RECOMMENDATION]`, and `[UNVERIFIED]`, or the parent skill's equivalent evidence labels, consistently.