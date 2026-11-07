---
name: infrastructure-guide-authoring
description: Write infrastructure/IT guides to the vault from user specs.
---

# Infrastructure Guide Authoring

Write <mark style="background:#ff6b6b;color:#000">comprehensive, multi-section infrastructure and IT configuration guides</mark> to the user's Obsidian vault at `~/My Vault/Hermes/`. This is for the recurring pattern where the user describes their environment and asks for a complete setup guide — not a quick note, but a <mark style="background:#ffd43b;color:#000">structured reference document with configuration steps, verification procedures, and environment-specific detail</mark>.

## When to Use

- The user describes an environment (subnets, domains, device counts, OS versions) and asks for a complete setup/configuration guide
- The user needs a reference document for a multi-step infrastructure procedure (DNS, firewall, deployment, security, networking)
- The user has already written similar guides (e.g., SSL cert setup, printer deployment, DNS filtering) — this is the same class of work
- <mark style="background:#ffd43b;color:#000">The user asks you to update an existing guide</mark> — append a new section (e.g., user onboarding), update a section's status (e.g., "optional" → "active"), or revise content. Read the existing file first, plan targeted inserts/patches, apply them.
- The output is a `.md` file saved to `~/My Vault/Hermes/` with frontmatter, tiered highlights, and the Title Case With Spaces filename convention

## Multi-Note Project Packs (in `Projects/`)

When the user asks for a **written plan / runbook** for a large infra project as a
multi-note Obsidian project folder (not a single guide note), use the structure in
`references/project-folder-documentation-pack.md`: a hub note with frontmatter + a
`base` folder-contents block, numbered 00–06 sibling notes (overview/decisions, find
affected users, deploy, fallback, rollout+comms, enforcement+timeline, consolidated
scripts), cross-linked with wikilinks. Key constraint: the vault's AGENTS.md permits
`.md` files ONLY, so embed all copy-pasteable scripts/config as fenced code blocks
inside markdown notes rather than writing `.ps1`/`.json` files.

## Output Mode: Print vs. Save

- If the user asks for a **template, guide, or example**, print the complete copy-pasteable Markdown directly in chat by default.
- Do **not** create or modify a vault file unless the user explicitly asks to save, write, or create it.
- If the user says "print it out in chat," stop any file-oriented plan and deliver the content in the response only.
- Keep the response focused on the requested artifact; do not repeatedly announce delegation or future work.

## Low-Friction Configuration Documentation

For recurring configuration-record work, use one note per major system or service—not one note per ticket, device, package install, or routine action.

Document durable facts that help another administrator troubleshoot, recover, audit, or take over:

- Purpose, owner, authoritative source, scope, dependencies, baseline, recovery path, and verification checks
- Assignment logic, filters, exclusions, policy ownership, and security boundaries
- Service paths, network requirements, certificates, backups, monitoring, and rollback references
- Configuration-level change history with links to the implementing ticket

Keep transient operational detail in the ticket, audit log, or platform history instead:

- Individual incidents, commands, sync results, alert timelines, temporary exclusions, routine installs, package updates, and one-time remediation
- Secret values, passwords, private keys, tokens, recovery keys, or credentials

Use this threshold: update the permanent note only when the intended configuration, scope, ownership, dependency, recovery process, or lasting exception changes. A standard procedure can be documented once and then referenced by routine tickets.

### System-Specific Configuration Records

When the user asks what to document for a particular platform, keep the same durable-facts model but specialize the checklist rather than creating a narrow one-off workflow:

- **PaperCut:** record server/application identity, version and licensing references, directory integration and sync, users/groups, print servers/queues/drivers, printer locations, Print Deploy/Intune assignment design, secure release, quotas/rules, admin roles, certificates, network/DNS/firewall dependencies, database/storage paths, backups/restores, Wazuh/Zabbix monitoring, logging/retention, upgrade/recovery ownership, and configuration-level change history.
- **Linux servers:** record purpose, OS baseline, hostname/IP/DNS, VM/container placement, routes/firewall, SSH and sudo model, services/dependencies, application/config/data paths, mounts, certificates, backups/restores, monitoring/logging, patching, secrets references, recovery/rollback, ownership, and health checks.
- **Intune/Windows:** record enrollment/Autopilot flow, policy purpose, assignment groups, filter logic, exclusions, compliance/update-ring design, BitLocker/LAPS recovery locations (never secrets), local-admin model, and Intune-versus-GPO ownership.
- **Entra/AU/RBAC:** record AU purpose/membership/rules, role assignments and explicit scope, delegated permissions, Conditional Access dependencies/exclusions, break-glass recovery references, and owners.

For each record, include a short **documentation boundary** section: permanent notes hold design intent and recovery knowledge; tickets/platform history hold individual incidents, commands, sync results, temporary assignments, routine installs/patches, and exact actor/timestamp history. Prefer one note per major system or service, with links to runbooks and tickets, rather than one note per device or operation. See `references/configuration-record-checklists.md` for the reusable checklist.

For an infrastructure configuration template, include at minimum: identity and purpose; platform/version; network and access model; services and dependencies; application/configuration paths; storage; backups and restore; certificates; monitoring/logging; patching; secrets references; recovery/rollback; ownership; health verification; and change history.

## Structure Template

Every infrastructure guide should follow this section ordering unless the user specifies otherwise.

**Evidence confidence model:** When writing about cross-platform interactions, tool capabilities, or settings that carry risk, apply the evidence-grading pattern in `references/evidence-grading-patterns.md`: three-tier labels (Critical = vendor doc, Important = practitioner consensus, Notable = single source), source-anchored citations with access dates, explicit UNVERIFIED tags for unconfirmed claims, and an "Open questions only the live environment can answer" section. This protects both the reader and future agents from treating unverified claims as established fact.

```

# Title Case Guide Name

> Legend: <mark style="background:#ff6b6b;color:#000">Critical</mark> · <mark style="background:#ffd43b;color:#000">Important</mark> · <mark style="background:#a5d8ff;color:#000">Notable</mark>

## Overview

- What the guide covers
- Core problem being solved
- Environment summary (subnets, domains, device counts, OS versions)
- <mark>Key constraint or insight</mark> — the one thing the reader must understand

## Section 1: [Platform A] — Configuration

(Step-by-step, numbered or bulleted, with exact values from the user's environment)

## Section 2: [Platform B] — Configuration

(Continue for each platform involved)

## Section 3: Deployment / Rollout

(How to push the configuration to devices — Intune, GPO, manual, etc.)

## Section 4: Edge Cases & Workarounds

(Devices or scenarios that don't fit the standard deployment path)

## Section 5: Testing & Verification

- Commands to run on each device type
- Dashboard/console checks
- Side-by-side comparison test (IT vs non-IT, before vs after)
- Confirmation checklist table

## [Optional] Quick Reference / Decision Tree

(A flowchart, decision tree, or table that summarizes the main choices)

## Appendix: Saving This Guide to the Vault

(Include this section when the user hasn't already specified the vault path)

## Summary

(One-paragraph recap of the key takeaway)
```

## Workflow

### 0. Recover Source Material (Vault Inaccessible)

When the source vault files are not directly accessible from the current environment (e.g., Docker container, WebUI, remote shell):
1. Search past sessions with `session_search(query="relevant filename or topic")` to find when the file was previously read.
2. If found, scroll into the session to recover the file content via `session_search(session_id=..., around_message_id=...)`.
3. If not found in sessions, inform the user: "Vault not accessible from this environment — can you share the content?"
4. **Do not guess or fabricate** the file's content. Recover it from sessions or ask.

This is an alternative to writing to `/workspace/` as a blind fallback — prefer recovery over starting from nothing.

### 1. Parse the User's Specification

Extract and restate the key environment facts back to the user implicitly by embedding them in the guide:
- **Subnets, IPs, domains** — list them in the Overview
- **Device counts and OS** — shape the Deployment section around them
- **Constraints** — the shared-subnet problem, the non-removable setting, the legacy device — <mark style="background:#ffd43b;color:#000">these become the core tension of the guide</mark>
- **Platforms involved** — one section per platform (Cisco Umbrella, Windows DNS, Intune, etc.)

### 2. Research the Gap

If you need to fill in platform-specific details you don't know from memory, load the relevant research skill or web-research skill. The user's specification is the primary source; supplement with platform documentation.

#### 2.1 Verify vendor docs — never extrapolate or guess

When writing about <mark style="background:#ff6b6b;color:#000">Microsoft Entra ID, Intune, security features, RBAC, or any Microsoft product behavior</mark>:
- <mark style="background:#ff6b6b;color:#000">Check Microsoft Learn directly</mark> before stating a feature exists, a permission works, or a capability is supported. Do not extrapolate from memory or from what feels logically consistent.
- Use `curl -sL` against `learn.microsoft.com` URLs to scrape the actual docs. Parse the HTML with grep for key sections if web-research tools are unavailable.
- If the docs contradict your assumption, the docs win. Report the documented limitation even if it's inconvenient.
- <mark style="background:#ffd43b;color:#000">When the user says "check the docs first," that is a direct instruction.</mark> Stop and verify before continuing to produce output. This user values accuracy over speed on Microsoft platform details.

#### 2.2 Fallback when web-research tool is unavailable

The `web-research` tool may not be available in all environments (e.g., WebUI container, restricted profiles). When it's missing:
1. Use `curl -sL` against known documentation URLs (Microsoft Learn, vendor docs) to fetch HTML and grep for relevant sections.
2. Use `delegate_task` to have a subagent perform research with its own toolset if available.
3. If neither is possible, state clearly: "I cannot verify this from the current environment — here's what I know from existing knowledge, with the caveat that it may be outdated."

### 3. Structure the Guide

Use the Structure Template above, adapting sections to match the platforms involved. <mark style="background:#ff6b6b;color:#000">Every infrastructure guide should include a Testing & Verification section</mark> — this is what makes it a reference document rather than a brain dump.

### 4. Write with Tiered Highlights

Use the `vault-note-capture` skill's three-tier highlighting system for **architectural reference guides and design documents**:
- <mark style="background:#ff6b6b;color:#000">Critical</mark> — Core constraints, deal-breakers, the key insight that makes the architecture work
- <mark style="background:#ffd43b;color:#000">Important</mark> — Architecture decisions, caveats, step rationale
- <mark style="background:#a5d8ff;color:#000">Notable</mark> — Optional context, tool trivia, alternative approaches

**Exception — how-to guides and instructional step-by-step documents: do NOT apply tiered highlighting.** The `<mark>` tags interfere with copying commands, config blocks, and code snippets. Use plain Markdown only. Omit `highlight_tiers` from frontmatter and omit the legend line. This applies to any guide whose primary deliverable is copy-pasteable commands and configs rather than architectural understanding.

### 5. Include Configuration Blocks

<mark style="background:#ffd43b;color:#000">Use real values from the user's environment</mark> in code blocks, commands, and config snippets. Placeholders like `<your-org-id>` are acceptable only when the user hasn't provided the value — but note it as a gap.

#### 5.1 Entra custom roles — full permission paths, verbatim format

When documenting Microsoft Entra custom roles, <mark style="background:#ff6b6b;color:#000">include the full `microsoft.directory/...` permission path string</mark> (e.g., `microsoft.directory/bitlockerKeys/key/read`), not just the friendly description (e.g., "Read BitLocker metadata and key on devices"). The user's preferred format is: `microsoft.directory/...` path on one line, description on the next. Mirror that pattern exactly.

The user explicitly said they want both roles "always full spelled out from and for ever" — every time you reference an Entra custom role, include the full `microsoft.directory/...` path. Never abbreviate or summarize.

**Do this:**
```
microsoft.directory/bitlockerKeys/key/read
Read bitlocker metadata and key on devices
```

**Not just:**
```
| Read BitLocker metadata and recovery keys |
```

When the user provides a list of available permissions from their tenant (e.g., a paste of all `microsoft.directory/...` entries), use it as the authoritative source. Cross-reference against Microsoft Learn, but prefer the tenant-sourced list — it's what's actually available.

For Intune custom roles, Intune uses its own RBAC permission names (portal checkboxes) and Graph API resource action names (e.g., `MANAGED_DEVICES_READ`, `REMOTE_TASKS_REBOOT_NOW`). These are not `microsoft.directory/...` paths. Note that difference explicitly so the user isn't confused about why Intune permissions look different from Entra permissions.

#### 5.2 Entra role assignment troubleshooting — wrong tab, wrong name

When the user assigns a custom Entra role to an AU and cannot find the target group:

1. **Check the tab.** The Add assignments flyout has tabs: All, Users, Groups, Enterprise applications, Agent identities. If the user searches on the **Users** tab for a **group**, they get 0 results. Switch to the **Groups** tab.
2. **Check the name.** The actual deployed group name may differ from what the design doc or guide says. The user's tenant might have `NOMMA Help Desk` not `NOMMA - Role - Help Desk`. Search the actual Entra groups list first to confirm the real name, then use that in the guide. Do not trust the design doc blindly — verify against the tenant.
3. **Check role-assignable flag.** The note "Only groups eligible for role assignment are displayed" means the group must have `isAssignableToRole = true` (set when the group was created). If the group was not created as role-assignable, it won't appear — you'd need to assign roles to users directly instead.
4. **Check propagation.** After adding the group, Entra roles can take 15–30 minutes to propagate. Intune roles can take up to 1 hour. Advise the user to wait before testing.

### 6. Include a Decision Tree or Quick Reference

When the guide has multiple paths (e.g., different device types, different deployment methods), add a decision tree or table at the end that summarizes the choices. This is what makes the guide useful for later reference.

### 8. Propose and Execute — Don't Loop

After reading the source material, propose changes briefly (2–3 sentences) and then **execute immediately unless the user explicitly asked for approval**:
- If the user says "write it," "give me the guide," or "go ahead" — write it. Do not ask for approval on every subsection.
- If the user says "grill me on questions" — ask the minimum questions needed (3–5 max), then build the guide. Do not ask follow-up questions on every answer unless a critical dependency is missing.
- <mark style="background:#ffd43b;color:#000">When the user says "give me the step by step guide" after you proposed changes, that is a signal to stop asking and execute.</mark> Apply the changes directly.

### 9. Verify

After writing:
- Re-read the first and last few lines to confirm structure
- Run the tag-balance check from `vault-note-capture` skill
- Verify the filename is Title Case With Spaces, no dashes
- Verify frontmatter has correct tags, source, and date

## Pitfalls

- **Don't write a plan, write a guide.** The user wants a complete reference document they can come back to, not a project plan. Include exact commands, exact values, and verification steps.
- **Don't skip the verification section.** A guide without testing steps is incomplete. Every infrastructure guide must include concrete commands to run and expected outcomes.
- **Don't use placeholders when values are known.** If the user told you the subnet is 10.6.4.0/22, use that value throughout — don't write `10.0.0.0/16` or `<subnet>`.
- **Don't nest mark tags.** See `vault-note-capture` pitfalls for details.
- **Don't assume the user wants a file.** If the user asks for a guide or template, print the complete copy-pasteable content directly in chat by default. Do not create or modify a vault file unless the user explicitly asks you to save/write it. If they ask for a guide, write the guide in the response; if they ask for a quick answer, give a quick answer. The trigger is a request for useful reference content, not permission to perform a file write.
- **Check vault accessibility.** The vault at `~/My Vault/` may not exist on the current machine. See `vault-note-capture` skill's **Vault Accessibility** section for fallback behavior — write to `/workspace/` when inaccessible.
- **<mark style="background:#ff6b6b;color:#000">Don't get stuck in the ask loop.</mark>** When the user says "write it," "give me the guide," "go ahead," or "give me the step by step guide" — stop asking questions and execute. Asking 3–5 clarifying questions up front is fine; asking 10+ or following up on every answer suggests you're overthinking. The user wants a delivered artifact, not a Socratic dialogue. If critical info is missing, ask once and include a "[Update this value]" placeholder for the unknown.
- **<mark style="background:#ff6b6b;color:#000">Verify Microsoft docs before stating a feature.</mark>** Never extrapolate or assume a Microsoft Entra/Intune RBAC feature exists based on logical consistency. Check the actual Microsoft Learn page. The user will call you out if you guess. See §2.1 and `references/au-device-dynamic-membership.md` for the pattern.
- **<mark style="background:#ffd43b;color:#000">Start from step 0 unless confirmed otherwise.</mark>** When giving guidance on multi-step infrastructure work, do not assume the user has already completed any prerequisite step. If you say "once you've done X, then do Y" and the user responds "I did not," that means you jumped ahead. Always present the full path from the beginning and let the user tell you where they are. Prefer "If you haven't done X yet, here's how" over assuming it's done.
- **<mark style="background:#ff6b6b;color:#000">Verify actual deployed names — don't trust the design doc blindly.</mark>** The group, AU, and role names in a design doc or earlier guide may not match what's actually deployed in the tenant. The user's tenant may have `NOMMA Help Desk` instead of `NOMMA - Role - Help Desk`. Before telling the user to search for a name, confirm the real name exists (or ask the user to check). Misleading the user with a wrong name wastes their time and erodes trust. See §5.2 for the full troubleshooting pattern.
- **<mark style="background:#ff6b6b;color:#000">Restricted Management AU will lock you out too — even as GA.</mark>** If the guide recommends setting the **Restricted management** toggle to Yes on an AU, also warn the reader that this blocks **everyone** including Global Administrators from changing AU membership or the setting itself — through the GUI. The toggle is greyed out once enabled. To fix it, you must use Graph API (Graph Explorer or PowerShell). Document the recovery steps alongside the recommendation. See `references/au-restricted-management.md` for the full recovery procedure and best practices. **Best practice:** configure all role assignments and memberships FIRST, then enable Restricted Management LAST.

## Related Skills

- **`vault-note-capture`** — formatting rules (frontmatter, highlighting, filenames). Always load this alongside when writing to the vault.
- **`web-research`** — platform documentation research when you need to fill in details.

## Reference Files

- `references/vault-session-recovery.md` — recovering source material from past sessions
- `references/au-device-dynamic-membership.md` — verified Microsoft docs on Entra AU dynamic device rules
- `references/entra-helpdesk-role-paths.md` — full `microsoft.directory/...` permission path catalog for NOMMA Help Desk Entra custom roles (BitLocker, Cadet Profile Editor) and Intune Graph API resource action names
- `references/au-restricted-management.md` — Restricted Management AU gotcha: lock-out mechanics, recovery via Graph API/Graph Explorer/PowerShell, best practices
- `references/project-folder-documentation-pack.md` — multi-note project pack structure (hub + numbered 00–06 notes, `base` folder block, wikilinks), the AGENTS.md `.md`-only constraint, and post-delegation verification
- `references/evidence-grading-patterns.md` — evidence confidence model: three-tier labels (Critical = vendor doc, Important = practitioner consensus, Notable = single source), source-anchored citations with access dates, explicit UNVERIFIED tags, and the "open questions" pattern for cross-platform guides