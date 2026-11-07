---
name: repository-orientation
description: "Use for read-only repository orientation briefs."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [GitHub, repositories, orientation, codebase, evidence, read-only]
    related_skills: [github-repo-management, codebase-inspection, github-code-review]
---

# Repository Orientation

Produce a concise, evidence-backed orientation brief for a repository when the user wants to become familiar with a project rather than implement changes. This is a discovery workflow, not a code-review or build workflow.

## Trigger and scope

Use when the user asks to “set yourself up with,” familiarize yourself with, map, orient to, or establish ongoing context for a public repository. Treat the work as read-only unless the user explicitly authorizes implementation or repository writes.

## Source and safety rules

1. Prefer the official repository, its default branch, official raw files, and repository documentation.
2. Query metadata before reading content so the default branch is known. Pin the report to the inspected branch, commit SHA, and UTC inspection time.
3. Use a temporary shallow clone outside the user workspace, or official GitHub pages/raw URLs. Never install project dependencies merely to orient yourself.
4. Do not modify the user workspace or upstream repository. Do not create commits, issues, pull requests, releases, or configuration changes. Do not use credentials for public read-only discovery.
5. Report commands as documented or inspected unless they were actually executed. Do not infer successful builds, tests, lint, or runtime behavior from scripts alone.

## Evidence-first workflow

1. Inspect repository metadata: default branch, description, primary language, license, and current commit.
2. Inspect the top-level tree and workspace/package layout.
3. Read, in roughly this order: README; contributor/agent guidance; root package manifests and lock/workspace files; environment examples; development/database/deployment docs; Docker files; CI workflows; package manifests for major applications.
4. Build a claim-to-source map. Every material claim needs an exact repository path and official GitHub URL. Use commit-pinned links when practical; branch links are acceptable when the report explicitly records the inspected SHA.
5. Cross-check README claims against manifests and operational docs. Preserve contradictions as caveats instead of silently resolving them.
6. Distinguish `documented fact` from `reasonable inference`. Mark undocumented areas explicitly.
7. Before finalizing, confirm the clone is temporary, the user workspace was not modified, and no dependency installation or project execution occurred unless explicitly permitted.

## Follow-up access and availability questions

When a user asks how to access a repository-backed product after orientation, treat this as a fresh, source-verified question rather than reusing orientation assumptions:

1. Separate access modes: publicly hosted service, official documentation, local development, self-hosted deployment, and CLI/onboarding.
2. Verify the current hosted URL and whether it actually exposes public signup/login or only a marketing/documentation page. A domain mentioned in repository docs is not proof of a live public instance.
3. Verify the current install/onboarding command, prerequisites, default local URL, and authentication requirements from official repository or vendor sources.
4. Clearly label each item as `confirmed`, `documented but not live-verified`, or `not confirmed`. Never imply that the user already has an account, that a hosted deployment is public, or that an install succeeded.
5. If verification is delegated or asynchronous, do not present an unverified hosted-access claim as settled fact before the evidence returns.

This prevents a common failure mode: giving a plausible product URL and local command while leaving the actual hosted availability, signup path, and execution status unverified.

## Required brief coverage

Cover all eight sections:

1. Project purpose and high-level architecture.
2. Repository layout and major packages/apps.
3. Languages, frameworks, and dependency/package managers.
4. Documented install, run, test, lint, and build commands.
5. Configuration and environment requirements.
6. Persistence, integrations, and deployment clues.
7. Contribution and development conventions.
8. Current caveats, limitations, stale documentation, and uncertainty.

If a command or topic is missing from the repository, say “not documented in the inspected sources.” Do not manufacture a conventional command.

## Report format

When the caller supplies a strict output schema, follow it exactly. Otherwise use:

- Scope: repository URL, branch, commit, inspection time, read-only status.
- Orientation brief: the eight sections above.
- Evidence: exact paths/URLs and commands used.
- Validation: self-check against all eight sections and non-modification constraints.
- Risks/unresolved items: version drift, contradictory docs, unrun commands, external dependencies, or unclear ownership.
- Recommended next step: pin a commit and read project-local agent/spec/development docs before implementation.

Keep the prose concise but technically useful. The deliverable is the evidence-backed brief, not a generic architecture essay.

## Common pitfalls

- Using the current branch name without recording the commit SHA.
- Treating README marketing language as implementation proof.
- Claiming that scripts were run when only manifests were read.
- Installing dependencies or running builds/tests during a read-only familiarization task.
- Searching only the README and missing package manifests, CI, environment examples, or deployment docs.
- Silently reconciling contradictory documentation, especially database/deployment claims.
- Reporting a root `lint` command when no such script exists; distinguish CI lint gates, package-local lint scripts, and token/static checks.
- Leaving a temporary clone in the user workspace or modifying tracked files while investigating.

A concise evidence-map and final-brief template is in `references/read-only-orientation.md`.
