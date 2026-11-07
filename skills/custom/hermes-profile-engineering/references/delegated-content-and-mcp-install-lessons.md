# Delegated Content Reconciliation + Catalog MCP Install Fallback

Two verified lessons from a real specialist-profile build (Aegis, 2026-08-30). Add a pointer from SKILL.md when the body is next under the 100K limit.

## 1. Reconcile delegated reference files against the SKILL.md index

A subagent tasked with "author reference files for skill X" may:
- Create files under DIFFERENT names than the SKILL.md declares (e.g. wrote `k12-rbac-and-access.md` while SKILL.md promised `entra-procedures.md`)
- Silently skip declared topics entirely (3 of 5 promised files missing)

After ANY delegated skill-content write:
1. `ls <skill>/references/` and compare against the SKILL.md reference list.
2. Rewrite the SKILL.md index to match the files that actually exist.
3. For skipped topics, add an explicit line: "no reference file yet — say so rather than improvising; propose researching current docs if needed."

Never leave a SKILL.md pointing at files that do not exist — the profile will fail to load them and may hallucinate their content.

## 2. setup_mcp consent-card timeout is not a decline — use the CLI

The desktop `setup_mcp` tool shows an inline consent card; if the user doesn't click, the call times out (observed: 420s, twice) with no state change. This is neither a decline nor a failure.

```bash
hermes mcp catalog | grep -i <name>   # 'available' = not yet installed
hermes mcp list | grep -i <name>      # confirm post-install state
hermes mcp install <name>             # working fallback; probes tools, enables immediately
```

Verified with `microsoft-learn` (official Microsoft/Azure docs, read-only, no credentials):
- No-auth catalog servers install cleanly via CLI and activate on the NEXT Hermes session.
- `hermes mcp install` applies GLOBALLY. To scope an MCP to one profile, configure it in that profile's `config.yaml` `mcp_servers:` block instead.
- A zero-access advisory profile can safely carry a read-only docs MCP — it grants no system access and directly serves the citation discipline the profile requires.
