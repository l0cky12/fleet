# Product/Software Spec-Sheet Prompt Pattern

Authoritative reference from the Linux parental-control spec-sheet session (2026-09-02).

## Pattern summary

A deep-research prompt whose deliverable is a full technical specification (not an implementation plan) for a software product, with embedded design decisions agreed upstream via the grill-me skill.

### When to reuse this pattern

- User says "build me a prompt from scratch to make a spec sheet for [product type]"
- User has design decisions already in mind but needs them researched: what Linux mechanisms make each feature work, what prior art exists, what bypasses are realistic, what acceptance criteria are reasonable
- The deliverable is a **spec sheet** — the report IS the spec, it does not scaffold or build the app

### Structure of these prompts

The prompt body has four distinct blocks:

**1. Established Facts (Immutable — Do Not Re-Investigate)**
All design decisions the user made during the grill session, embedded so the researcher never re-asks them. Covers: purpose, parent/admin role, adversary capability (the hard constraint), enforcement model with sub-details, numbered required features (mandatory), excluded features, deliverable boundary.

**2. Scope Boundary**
Explicit numbered lists of what the research covers (features, mechanisms, prior art, bypass paths) and what it does NOT cover (other OSes, implementation, code, deployment, cloud providers).

**3. Research Questions by Bucket**
- Feature mechanisms: For each feature, what Linux mechanisms, kernel interfaces, systemd units, PAM modules, network facilities could enforce it. Exact commands, config formats, permission models. Self-heal patterns. Per-user config.
- Prior-art projects: minimum 5, each with full schema (name + URL to source repo, actual enforced features, technical mechanism, known bypasses, license, last activity).
- Bypass reality: realistic attack paths given the adversary's actual capabilities. Which layer each defeats. What mitigation exists.
- Network/second-layer design (when applicable): technical mechanism, bypasses not stopped, local machine configuration.

**4. Required Report Structure (11 sections, enumerated)**
1. Overview and design goals
2. Threat model (adversary, trust boundaries, attack paths)
3. Per-feature specification (behavior, UI as [DESIGN RECOMMENDATION], mechanism, data stored, failure/tamper behavior)
4. System architecture
5. Prior-art comparison table
6. Bypass-resistance analysis and hardening checklist
7. Network/second-layer design (optional companion, not solution)
8. UX walkthrough
9. Acceptance criteria
10. Unknowns, conflicts, and unverified claims
11. Source appendix

Key differences from the infrastructure-guide pattern:
- Feature-first, not deployment-sequence-first
- Adversary threat model is a required section (not relevant to infrastructure)
- UI description labeled as DESIGN RECOMMENDATION
- Mandatory unknowns section (infrastructure guides had "open questions" as close, not a dedicated section)

### Grill-me integration

For product spec-sheet subjects, the grill session must establish before prompt authoring:
1. Who uses it, who attacks it
2. Honest threat model (adversary privileges)
3. Enforcement/security model choice
4. Full feature set (inclusions and exclusions)
5. Deliverable boundary (prompt only or run it too)

See the parent SKILL.md's "Grill first" subsection for the established grilling discipline.

### Verified prompt copy (2026-09-02, Linux parental-control spec sheet)

The full prompt authored by Oracle in this session is the authoritative template. Key features:
- Embedded environment block with child-has-root constraint
- Mandatory prior-art: Timekpr-Next, GNOME Parental Controls / malcontent, Nuttree, OpenDNS/NextDNS, opensnitch
- Evidence labels: VERIFIED, ANALYSIS, CONFLICT, UNKNOWN, DESIGN RECOMMENDATION
- Bypass table covering 10+ attack paths (Live USB, single-user mode, kill daemon, edit config, DoH, clock change, uninstall, portable apps, VM/container escape, VPN/Tor)
- Acceptance criteria minimums: 11 sections non-empty, every claim labeled, 5+ prior-art projects, 10+ attack paths, 3+ unknowns, 15+ source entries
- Self-check numbered checklist (9 items) as final verification gate