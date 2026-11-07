---
name: hermes-extension-discovery
description: "Use when finding safe Hermes plugins, skills, or extensions."
version: 1.0.0
---

# Hermes Extension Discovery

Use when a user wants to discover, compare, or install-ready assess extensions for Hermes Agent. Establish the extension surface first; Hermes has distinct, incompatible systems.

## Classify the request

| User wants | Extension surface | Primary location / signal |
|---|---|---|
| Native Desktop panes, pages, status items, palette commands, keybinds, themes | Desktop UI plugin | `$HERMES_HOME/desktop-plugins/<id>/plugin.js`; imports `@hermes/plugin-sdk` |
| Web dashboard tabs, slots, dashboard themes | Dashboard plugin | Dashboard SDK and a dashboard manifest; not a Desktop plugin |
| Tools, hooks, slash commands, gateway capabilities, provider integrations | General Python/gateway plugin | Usually `$HERMES_HOME/plugins/<id>/` or a package entry point |
| Reusable procedural capability | Skill | `hermes skills` / a skills tap; not a plugin |
| External service/tool interface | MCP server | MCP configuration; not a plugin by default |

## Discovery workflow

1. State which extension surface is being sought and warn that install paths/APIs are not interchangeable.
2. Prefer first-party sources: current official Hermes docs and the NousResearch GitHub organization.
3. For Desktop UI plugins, use the official Desktop Plugin SDK and GitHub code search for `"@hermes/plugin-sdk"` or `"desktop-plugins" Hermes`.
4. Consult the official `hermes-example-plugins` repository for reference implementations, but inspect each example's intended surface before recommending it.
5. Community releases are commonly shared in the Nous Research Discord `#plugins-skills-and-skins` channel; treat them as third-party code and assess before installation.
6. Before recommending installation, inspect the repository/readme and confirm:
   - target surface and supported Hermes version;
   - expected install path;
   - permissions, network calls, secrets, and backend components;
   - whether the project is maintained and has reproducible source;
   - profile scope: extensions are installed under the intended `$HERMES_HOME`.
7. Do not claim a marketplace exists unless the official docs currently document one. If none is documented, say that discovery is repository/community based.

## Desktop plugin recognition

A genuine disk-loaded Desktop plugin normally has a single plain-JavaScript ESM file at:

```text
$HERMES_HOME/desktop-plugins/<plugin-id>/plugin.js
```

The folder and exported plugin `id` must match. It should use the Desktop SDK import:

```javascript
import { host } from '@hermes/plugin-sdk'
```

Desktop plugin files are loaded uncompiled: JSX syntax and arbitrary package imports are not valid without an explicit build/distribution process. Do not confuse a project aimed at `$HERMES_HOME/plugins/` with a native Desktop UI plugin.

## Profile-persona (`SOUL.md`) discovery

When the user asks for Hermes agent "configs," "agents," or role definitions, establish which artifact they mean before searching:

- **`SOUL.md`** — the profile's durable persona, operating boundaries, voice, and decision rules.
- **`config.yaml` / `profile.yaml` / `distribution.yaml`** — runtime configuration and distribution structure.
- **`SKILL.md`** — a reusable task procedure, not a role/persona definition.

When the user explicitly asks for `SOUL.md`, make direct links to actual `SOUL.md` files the primary results. Verify that each source is genuinely Hermes profile/distribution material through adjacent `profile.yaml`, `config.yaml`, or `distribution.yaml`. Do not substitute skill-only sources. Label generic templates separately from specialist personas, and report role gaps plainly rather than relabeling generic prompts as a match.

## GitHub specialist-persona discovery

When the user wants a specialist agent/profile for a domain (for example Linux administration, Bash automation, or incident response), prioritize reusable role artifacts over skill-only repositories:

1. Prefer an actual `SOUL.md`; otherwise inspect `CLAUDE.md`, `AGENTS.md`, or a framework-native agent persona file.
2. Verify the exact artifact path by fetching raw Markdown or using repository-tree metadata; do not rely on GitHub search snippets.
3. Check the latest push/commit signal, but label it as repository-level maintenance—not proof that the individual persona file changed then.
4. Treat persona text as executable policy: assess read-only-first discovery, approval gates for state changes, evidence requirements, rollback/validation expectations, and boundaries that prevent ownership drift into adjacent domains.
5. For cross-framework adoption, label the result **needs adaptation** unless it is already a Hermes profile. Claude Code, OpenClaw, and generic agent prompts are not drop-in Hermes-compatible.
6. If no safe, accessible `SOUL.md` meets the need, recommend combining a trusted sysadmin approval/evidence model with a separate defensive scripting policy instead of importing a permissive persona verbatim.

For a Debian/Proxmox Linux-sysadmin profile, maintain this routing boundary: Linux host diagnosis and safe Bash utilities belong to the sysadmin profile; Terraform, Ansible, CI/CD, Kubernetes, and container-platform design remain DevOps/IaC work. Require heightened confirmation for destructive operations, access-control changes, firewall/network changes, package removal, reboot, storage, and Proxmox lifecycle actions.

## Safety and recommendation format

- Discovery and assessment are read-only; do not install or enable third-party code without explicit user approval.
- Label source provenance: official, example/reference, or third-party/community.
- Separate confirmed compatibility from unverified claims.
- Give direct URLs and a short explanation of what each resource offers.

## References

See [references/official-discovery-sources.md](references/official-discovery-sources.md) for the current authoritative starting points and search queries.
