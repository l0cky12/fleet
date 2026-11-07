---
name: coding-agent-prompt-authoring
description: "Use when drafting repository-aware coding-agent prompts."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [prompting, coding-agents, repositories, implementation, handoff]
    related_skills: [repository-orientation, multi-agent-repository-workflows, specialist-response-delivery]
---

# Coding-Agent Prompt Authoring

## Overview

Create a single, copy-pasteable implementation prompt that translates a user's feature request into concrete repository-aware instructions for a coding agent. The prompt is a handoff artifact, not an implementation report: it must separate discovered facts from requirements, preserve user scope, and avoid adding workflow noise the user did not request.

## When to Use

- The user asks for a prompt to give a coding agent.
- A requested feature needs repository-specific routing, role, database, UI, or test guidance.
- The user wants an existing coding prompt simplified, corrected, or made less tool/workflow-specific.

Do not use this skill to implement, review, or commit code.

## Workflow

### Pre-step: Capture grilling decisions as prompt requirements

When the user has already been grilled about a project (via `grill-me` or similar), **extract every decision into the prompt before writing any other section.** The grilling produced structured choices — do not re-ask or paper over them. Each decision maps to a distinct section of the prompt:

| Grill decision | Becomes in prompt |
|---|---|
| Language/runtime | Toolchain install, build system, test framework, base image |
| UI toolkit | Dependency list, component architecture, dev-server command |
| Distribution targets | Build flags, CI matrix, install-script distro detection |
| Alert/report transport | Config file fields, credential storage, send-on-event contract |
| Feature scope (phased vs all) | Task list ordering, acceptance-criteria gating |
| Verification rigor | Mandatory test types, coverage target, CI job definitions |
| CI platform | Workflow file location, runner-os, secret injection pattern |

**If a decision from the grill is absent from the prompt, a future implementer will guess wrong.** The prompt must carry every closed decision as a hard requirement, not a recommendation. Mark any decision the grill left unresolved as `[UNRESOLVED — set by implementer]`.

- Completion: every decision from the grilling session maps to at least one concrete requirement in the prompt.

### Pre-check: Verify the feature doesn't already exist

Before writing any prompt, search the target repository for an existing implementation of the requested feature. It may exist under a different name, widget class, directory, or config path — search broadly by keywords, related file names, and related config references. If a full or near-complete implementation exists, the task shifts from a build prompt to a **modification or integration prompt** (extend what works, don't rebuild). If you skip this check and dispatch a build prompt for something already present, the implementer duplicates existing code and the user maintains two parallel implementations.

**Ambiguous match: exists but different shape.** When the pre-check finds an implementation but it does not match the user's described behavior (e.g. a two-way toggle when the user described a one-way action, or a complex multi-step flow when the user expects a single button), do not silently convert to a modification prompt. Show the user what exists and its actual behavior, then clarify what is missing. The user may not recognize the existing feature, may want the existing affordance made more visible, or may want something genuinely different. A prompt type that assumes full equivalency produces a change the user doesn't need or a build the user never asked for.

- Completion: for ambiguous matches, the user confirmed that a modification prompt matches what they want; else the original build prompt proceeds.

1. **Establish the prompt target.**
   Capture the repository path, requested outcome, exact user-visible behavior, and authorization rules. Preserve the user's role vocabulary, then map it to repository role names only when discovery proves the mapping.
   - Completion: the feature goal and access matrix are explicit.

2. **Inspect before tailoring.**
   When repository access is available, perform read-only orientation first: stack, routes, auth/role source, navigation component, API/data layer, migrations, existing partial feature files, and validation commands. Use exact paths only when observed.
   - Completion: every repository-specific instruction in the prompt has a discovered source.

3. **Write requirements in enforcement order.**
   Put server-side authorization before client navigation and rendering. For role-scoped data, require the server to derive scope from trusted authenticated identity, constrain queries accordingly, and reject denied direct API requests. Treat hidden navigation and route redirects as defense in depth.
   - Completion: the prompt cannot be satisfied by client-side filtering alone.

4. **Specify usable UI behavior.**
   State which roles see the navigation item, whether desktop and mobile share a navigation source, direct-route behavior for forbidden users, and readable data states: loading, empty, error, success, responsive layout, labels, and safe field rendering.
   - Completion: a user can tell what each role sees and cannot access.

5. **Request focused evidence.**
   Require tests of production-facing API authorization, role-filtering non-bypass, direct route protection, navigation visibility, and meaningful UI states. Require actual command results, not claimed passes.
   - Completion: every key role boundary has a testable acceptance condition.

6. **Honor scope and language preferences.**
   Include Git/GitHub workflow, commits, pull requests, branches, status/diff commands, deployment, or infrastructure rules only when the user explicitly asks for them or they are necessary to a stated safety boundary. If the user asks to remove GitHub-related material, remove all VCS references rather than retaining them as incidental process detail. Preserve a plain instruction not to overwrite unrelated existing files when applicable.
   - Completion: the prompt contains only requested or technically necessary operational detail.

7. **Deliver one canonical artifact.**
   Put the full prompt in one fenced block with no ellipses. If revising, replace the previous artifact with one consolidated version instead of providing patch instructions.
   - Completion: the user can copy one block directly into their coding agent.

## Prompt Structure

Use this order unless the user asks for a different format:

1. Role and repository location
2. Objective and acceptance behavior
3. Existing-convention paths, if verified
4. Authorization and data-security rules
5. UI/navigation/direct-route requirements
6. Data/schema/API requirements, when needed
7. Tests and validation commands
8. Delivery-report format

Keep requirements measurable. Prefer “Student receives 403 from `GET /api/...` and no database query runs” over “secure the endpoint.”

## Multi-Prompt Batch Sessions

When the user asks for multiple prompts in one request (e.g. "build prompts for features X, Y, Z"), deliver **all of them consecutively in a single response**. Do not deliver one, wait for feedback, then deliver the next — the user expects the full sequence at once.

### Workflow

1. **Pre-survey the feature list against the repo** before writing any prompt. For each proposed feature, search the target repo for existing implementations — a feature that already exists should be dropped or rewritten as a modification prompt, not built fresh. This is a parent-side gate; do not push it into each build agent's iteration budget.

   **Issue-driven variant:** When the batch IS a set of GitHub issues, each issue body IS the authoritative spec — extract requirements, existing-state claims, and acceptance criteria from it directly. The pre-survey confirms each issue's claims against the repo (e.g. "Font size picker `src/appearance.ts` already exists" → verify that path and read its shape) rather than searching for feature existence from scratch. The issue's labels, design notes, and dependency references are the primary source; do not re-derive them.

2. **Identify shared context.** If multiple prompts target the same repo (e.g. several dotfiles fixes), extract the common context (repo path, Stow layout, AGENTS.md rules) and repeat it in each prompt — do not assume the implementer will read other prompts. Each prompt must be fully self-contained.

3. **Write them all before delivering.** Compose every prompt end-to-end before outputting any. This allows cross-referencing for conflicts (two prompts modifying the same file, two prompts owning different parts of the same new feature).

4. **Deliver sequentially in one message.** Present them as Prompt 1, Prompt 2, ... in execution order if dependencies exist, or in a sensible grouping if they are independent. Each prompt must be a copy-pasteable block.

5. **Each feature = its own PR/branch** unless the user explicitly says otherwise. Document this in each prompt: "Create a feature branch and PR for only this change."

### Autonomous-run mode (user unavailable)

When the user says "I will not be able to answer any questions or approve any commands" (or equivalent), each prompt must be fully self-contained with **all decisions embedded** — no placeholders requiring user input, no `[UNRESOLVED — set by implementer]` unless the implementer is authorized to choose. The prompt must state "The user is unavailable — decide all implementation details autonomously. Do not ask questions." Include this in the ground rules of every prompt in the batch.

### Batch vs. sequential delivery to the user

- **Batch delivery (to user):** All prompts in one response, even if they will run sequentially.
- **Sequential execution (by implementer):** Each implementer gets its own branch/PR. If prompt N+1 depends on prompt N's output (e.g. prompt 4 builds a tool that prompt 5's tests will use), state the dependency explicitly in both prompts.

### Cascading batch handoff

When the orchestrator has already dispatched a first wave of tickets to its own subagents and holds remaining tickets for a different agent (Claude Code/t3code), the prompt is a **carry-forward contract**: state which tickets are done (with commit hashes), the remaining frontier sorted by blocking edges, and the exact gate commands (with paths embedded). The `/implement-spec` skill as the invocation command, with a "Context pointers" block carrying the env-specific constraints and prohibitions. See `hermes-orchestrator-dispatch §3s` for the full dispatch workflow.

### Pitfalls

- **Sending prompts one-at-a-time.** When the user asked for "all of these" in one request, delivering one prompt and waiting for a reply makes them repeat themselves. Output the full batch.
- **Embedding shared context only in the first prompt.** The implementers have no conversation history — repeat the repo rules, target branch, and Stow conventions in every prompt.
- **Asking questions mid-batch.** When the user pre-declared they cannot respond (autonomous mode), do not ask questions about any prompt. Make the best decision and document it as assumed.
- **Assuming approval for state changes is implied by batch delivery.** Autonomous mode requires the user's explicit statement that they will not answer — do not assume it without that statement.

## Side-Effecting Automation Prompts

When authoring prompts for automations that write to external systems or send notifications:

1. Separate read/discovery steps from write steps, but preserve the user's explicitly confirmed write and send behavior.
2. Require exact identity/resource matching, idempotency, concurrency protection, rate-limit semantics, and read-after-write verification.
3. Define malformed, missing, duplicate, unavailable, and transient-error handling; specify what is skipped, retried, logged, or notified.
4. Keep credentials out of prompts and source code; use named environment variables or secret storage placeholders.
5. Specify the schedule and timezone precisely, and require a structured execution summary with counts and unresolved items.

## Research-First Implementation Prompts (Reverse-Engineering a Reference)

When the user wants to replicate a feature from another project (like Omakub/Omarchy, a reference Linux distribution, or any open-source implementation) into their own config or dotfiles, the prompt is driven by **upstream source code research** rather than repo inspection or a spec document.

### When to Use

- The user saw a feature in a video, demo, or another project and wants a similar feature in their own config.
- The feature's behavior is well-documented but its implementation details (scripts, keybindings, state management) live in a reference project's source.
- The target is the user's own dotfiles or config repo, not a greenfield application.

### Workflow

1. **Feature identification.** Extract the exact behavior from the video/demo/manual: what keybinding, what it does, what happens on each press, what state it manages. List all of them even if the user only asked for one — upstream often groups related features.

2. **Upstream source research.**
   - Search for the project's GitHub repo with `site:github.com <project-name> <feature-description>`.
   - Search official documentation/manuals for the feature's hotkey, CLI command, and implementation notes.
   - **Read the actual source files** — scripts, config files, binding definitions — not just the docs. The docs describe *what*, the source describes *how*.
   - **Read PR discussions** — the upstream's PR and issue threads often contain the *fixed* version of a feature that corrects bugs in the original implementation. Example: Omakub's gaps toggle PR #3843 replaced hardcoded gap values with dynamic reads from `hyprctl getoption general:gaps_out -j`.

3. **Extract the core logic.** Condense what the upstream actually does into a portable description:
   - What commands/APIs does it call? (`hyprctl activeworkspace -j | jq -r .id`, `hyprctl workspacerules -j`)
   - How does it manage state? (flag files under `~/.local/state/toggles/`, named for the *off* state)
   - What CLI commands wrap the feature? (`omarchy toggle idle`, `toggle status`)
   - What edge cases did the upstream PRs fix? (dynamic gap reading, not hardcoded 10/5/2)

4. **Adaptation mapping.** Map the upstream logic to the target repo's conventions:
   - Keybinding syntax (e.g. Liam's dotfiles use `bindd = $mainMod SHIFT, Backspace, description, exec, $scriptsDir/script.sh` — not `SUPER + SHIFT + BACKSPACE`)
   - Script directory paths (`$scriptsDir/` vs absolute paths)
   - State file location and naming convention
   - Existing patterns to follow (e.g. the `pick()` function from `power-menu.sh` for rofi/fuzzel detection)
   - Stow package layout (source under `hypr/.config/hypr/`, never live `~/.config`)

### Lock in the Four Design Decisions

Before writing the prompt — between adaptation mapping and constraint encoding — clarify **these four decisions** with the user. They cut the design space from infinite to concrete. Skipping them means the implementer picks silently and likely gets it wrong.

| Decision | What it affects in the prompt | What to ask |
|---|---|---|
| **Renderer / UI backend** | Toolchain requirements, theme config, install dependencies | "Rofi, fuzzel, native, or backend-agnostic?" Match the user's existing toolchain — don't introduce a new one. |
| **Data format** | Parser requirements, config file path, user-extension mechanism | "Data-driven JSONC with per-key overlay mirroring the upstream architecture, or hardcoded in a script?" Data-driven = pairs with a parser (Python/bash/jq); hardcoded = simpler but harder to extend. |
| **Scope** | Which sections/items survive, which become `[UNRESOLVED]` stubs, what is omitted entirely | "Full port of every root section and submenu, or a core subset?" Every upstream item must be triaged: does it have a real equivalent in the user's setup? If not, it's a `[UNRESOLVED — stub]` or an explicitly omitted row with rationale. |
| **Location** | Exact file paths, stow package name, binding file path | "Dotfiles stow package, standalone ~/bin scripts, or new project?" Each location has specific path constraints and workflow rules. |

State each decision as a `Fixed design decision (immutable)` row in the prompt, exactly like the grill-decision table for from-scratch prompts. Present your recommendation (first option) and the rationale, just as you would for a `clarify` question's recommended choice.

5. **Constraint encoding.** Embed every target repo rule directly into the prompt:
   - "Only edit the Stow source path, never live ~/.config/hypr/"
   - "Script must have a `--dry-run` mode"
   - "Do NOT stage, commit, push, run stow, or reload Hyprland"
   - "Show git diff after edits"
   - Read the target repo's `AGENTS.md` during orientation — it encodes the maintainer's rules.

6. **Evidence grounding in the prompt.** Reference the upstream source by name so the implementer knows the prompt is grounded in real research, not guessed:
   - "Based on Omakub's `bin/omarchy-hyprland-window-gaps-toggle` and PR #3843 discussion"
   - "This matches the fix in PR #3843 — reads configured values dynamically instead of hardcoding"
   - "Based on Omakub manual §13 (Toggles, Idle & the Screensaver)"

### Prompt Structure for Research-First Prompts

Use this order when the prompt adapts an upstream implementation:

1. **Reference source** — what you researched and where (e.g. "Based on Omakub source at `bin/omarchy-hyprland-window-gaps-toggle`")
2. **What the feature does** — exact behavior description
3. **How the upstream implements it** — the core logic extracted in step 3
4. **Implementation instructions** — target-specific:
   - Files to create/modify with exact paths
   - Script contents or structure
   - Keybinding lines to add, in the target's syntax
   - State management approach
5. **Constraints** — target repo rules, safety guards, no-go actions
6. **Evidence required** — git diff, verification commands

### Key difference from other prompt types

Unlike repo-aware prompts (which inspect the target repo first) and from-scratch prompts (which design from a spec or grill session), research-first prompts:
- **Do NOT need the target repo's code structure** — they need the target repo's *conventions* (syntax, path layout, rules).
- **DO need the UPSTREAM's implementation detail** — not just the feature's surface behavior.
- **Adapt across projects** — the upstream's approach may need translation (e.g. Omakub's Lua bindings → Liam's `bindd` syntax, Omakub's shell scripts → a `$scriptsDir` script).

### Pitfalls

1. **Skipping the four design decisions.** The renderer, data format, scope, and location are the pillars any research-first prompt rests on. Writing the prompt without nailing these first wastes the implementer's time and produces a mismatched artifact. Always ask before writing.
2. **Hardcoding upstream literal values.** The upstream may hardcode `gapsout:10, gapsin:5, bordersize:2` but the target may use different defaults. Adapt to read from live config (`hyprctl getoption`) instead.
2. **Not reading PR comments.** The initial commit may have a bug that was fixed in a PR — if you only read the main branch at HEAD, you may miss the bug's existence. Read the PR discussion to understand what was wrong and why.
3. **Assuming upstream conventions match.** The upstream's keybinding syntax, script directory variables, and state file paths are project-specific. Always map to the target's conventions.
4. **Skipping the target repo's AGENTS.md.** The user's dotfiles repo may have explicit rules about Stow paths, dry-run modes, and commit constraints that the implementer must follow. Read it before writing the prompt.
5. **Over-constraining the prompt.** Research-first prompts naturally produce detailed implementation instructions (because you read the source). But the implementer still needs room to adapt — don't write every line of the script inline unless it's a short wrapper. Specify what it does and the key commands; let the implementer write the actual script.

### Related reference files

- `references/omakub-dotfiles-prompt-session.md` — example session: three Omakub features (gaps toggle, toggles menu, btop+float toggle) researched from GitHub source, PR discussions, and official manuals, then adapted into dotfiles prompts.

## From-Scratch (No-Repo) Build Prompts

When the build prompt targets a **greenfield project** with no existing repo, the standard structure shifts: there are no existing-convention paths, no routes to discover, no data layer to inspect. The entire design is embedded from a preceding `grill-me` session.

Use this structure instead of the standard `Prompt Structure` above:

1. **Role** — Not repo-aware; name the language and domain (e.g. "senior Go systems developer").
2. **Ground Rules** — Discovery phase before writing code, follow-the-spec rule, no scope creep, no secrets in source, toolchain expectations.
3. **Fixed Design Decisions (Immutable — Do Not Re-Litigate)** — A table or block listing every closed decision from the grill: language, UI toolkit, distro targets, config format, IPC mechanism, enforcement primitives, alert transport, testing rigor, CI platform, repo destination. Every grill decision maps here; mark any unresolved item `[UNRESOLVED — set by implementer]`.
4. **Architecture Requirements** — Module layout, service files, storage layout, runtime sandboxing, IPC paths. Ground these in documented mechanisms (systemd.exec, SCM_CREDENTIALS) cited from authoritative sources.
5. **Testing and Verification Gate** — Test types (unit, integration, static analysis), coverage expectations, CI workflow requirement. Every acceptance criterion from the spec must map to at least one automated test.
6. **Deliverables** — File paths, artifact list (source tree, install script, unit files, CI workflow, README).
7. **Return Format** — Self-report contract: STATUS, SUMMARY, file paths, test-gate output evidence (real command results), known limitations, any criterion not passing.

**Key differences from repo-aware prompts:**
- No orientation phase — the spec IS the convention source.
- The entire decision table is the "existing conventions."
- Architecture requirements replace the "routes/auth/UI" section — the implementer defines the code structure from the decisions, rather than conforming to an existing one.
- Verification gate is heavier — it must validate that the code MATCHES the design decisions, not just that it passes lint.

See `references/from-scratch-build-prompt-pattern.md` for the full validated prompt from the Linux parental-control session (2026-09-02).

### Variation: Prompt from an existing authoritative specification document

When the user already has a complete, authoritative specification (such as a multi-section product + technical spec), the from-scratch pattern shifts: the Fixed Design Decisions table is **extracted from the spec**, not from a grill-me session.

**Workflow differences from the grill-me variant:**

| Step | Grill-me variant | Existing-spec variant |
|---|---|---|
| Decision source | User's answers during grill session | Read and extract from the spec document |
| Decision extraction | Already in transcript — map directly | Must parse the spec yourself: read it in full, identify every closed decision, compile the immutable table |
| Ground Rule 2 | "Follow the spec sheet" (spec created from grill decisions) | "Follow the spec — it is the authoritative source of truth" — provide exact spec path or content |
| Fixed Design Decisions | Mapped from grill transcript | Extracted from spec's architecture, stack, Docker, security, and conformance sections |
| Testing & acceptance | Derived from spec sheet | Mapped from spec's own test IDs (T-001–T-032), acceptance criteria IDs (AC-001–AC-018), and build phases |

**Structural changes:**

1. **Provide the spec path or content up front in Ground Rules** — the implementer must read the spec before writing code. If it's a .docx or other binary format, handle extraction before prompt authoring (see `references/docx-extraction.md`).
2. **The Fixed Design Decisions table lists spec-embedded decisions only** — prefer quoting the exact spec section rather than paraphrasing when the spec is legally/normatively precise.
3. **Architecture Requirements reference the spec's own section numbers** — the spec already defines module layout, schemas, API endpoints, Docker compose, and scripts. The prompt should point to spec sections by number, not reinvent them.
4. **Testing and Verification Gate references the spec's own T-IDs and AC-IDs** — map spec's test cases and acceptance criteria directly so the implementer can self-check against the same gates the product owner defined.

**Pitfalls (beyond the Common Pitfalls list):**

- **Not reading the spec fully before writing.** A 100-page spec cannot be absorbed from the first 3 pages. Schedule the read as step zero; stating "read the spec first" in Ground Rules is insufficient — require evidence (section index, key decisions extracted) before code begins.
- **Paraphrasing over precision.** When the spec defines exact cookie names (`__Host-resonance_session`), Docker compose service structure, or API response envelopes, quote those directly rather than summarising. Agent drift happens in the paraphrase.
- **Embedding the whole spec inline.** A 100 KB spec in the prompt context drowns the instructions. Instead: provide the path (or a separate pasted block for prompt-only tools), and keep the prompt itself as the routing/navigation layer that references spec sections.
- **Assuming spec completeness.** The spec may define tables, schemas, and endpoint routes but not every implementation detail. State explicitly that the spec is authoritative where it speaks, and `[UNRESOLVED — set by implementer]` where it doesn't.

See `references/from-spec-build-prompt-pattern.md` for the full validated prompt from the Resonance Ledger build-prompt session (2026-09-03).

## Companion Verification Prompts

When a build prompt is deployed to a coding agent, produce a **companion verification prompt** as a separate artifact. The verification prompt is read-only — it audits the implementation against the spec and design decisions, then returns a structured defect report. It is handed to a **different agent** (or the same agent in a fresh session after the implementer reports done).

### Structure

1. **Role** — skeptical senior code reviewer and test engineer; read-only authority.
2. **Inputs** — Path to the source tree, path to the spec (spec-sheet), path to any prior-accepted research/findings.
3. **Ground Rules** — Read-only discovery first; evidence-or-silence (every pass/fail claim must cite a real command and its captured output); do not fix anything; privacy hard rules (verify no prohibited capabilities); no fabricated output.
4. **Verification Plan** in phases:
   - **Phase 1: Structure and Static Analysis** — Repo map, `go vet`/`staticcheck`/equivalent, confirm every locked design decision against the code and install script.
   - **Phase 2: Correctness Review (read code against spec)** — For each feature, read the implementing code and check mechanism, data ownership, tamper behavior, documentation honesty (enforcement window, threat model). Per-feature verdicts with file:line references.
   - **Phase 3: Test Gate Execution (run it independently)** — Run the full test suite with race detection, run the integration harness against the spec's acceptance criteria (criterion→test mapping table with pass/fail and real output), build/run UI if possible, load extension in browser if possible, verify install script and systemd sandboxing.
5. **Report Format** — `verification-report.md` containing verdict (VERIFIED / VERIFIED WITH GAPS / FAILED), structure findings, feature correctness findings, test gate evidence, defect list (severity + file:line + criterion violated), unverified items, spec deviations.

### Relationship to the build prompt

- The verification prompt is derived from the **same spec and same design decisions** as the build prompt.
- The verification agent is independent — it does not trust the implementer's self-report; it re-runs every gate itself.
- If the build prompt embedded a `Verify separately` requirement in its acceptance criteria, the verification prompt is the execution of that requirement.

### Distinction from the existing read-only audit pattern

The existing `references/read-only-audit-prompts.md` covers dotfiles/config inspection (bash syntax, shellcheck, stow integrity, dangling references). The companion verification prompt is a **full application audit against a specification**: it tests functional behavior (blocked app is killed, clock change triggers alert, profile isolation works), maps acceptance criteria to tests, and verifies architectural decisions (systemd sandboxing, IPC mechanism, config format). It produces a defect report, not a findings-with-suggestions list.

See `references/companion-verification-prompt.md` for the full validated prompt from the Linux parental-control session (2026-09-02).

## Existing-UI Restyling Prompts

When the user wants to restyle or redesign an existing UI element in a tool they self-host (like Hermes) — not build something new. The element lives in a first-party codebase you can search; the prompt modifies it in-place rather than creating a parallel implementation.

### When to Use

- The user shares a screenshot of a built-in widget or panel and says "make this look better" or "fix this UI."
- A built-in component in a tool they run locally needs visual rework (layout, color scheme, hierarchy, legibility).
- The rendering source is accessible on the system (Hermes source tree, dashboard static files, desktop app modules).

Do NOT use for creating new TUI dock widgets (use `tui-widgets` skill) or for generic frontend prompts where the user owns the codebase.

### Workflow

1. **Locate the rendering surface.** Before touching any code, identify which of the three Hermes UI surfaces renders the element (TUI dock widget, TUI built-in overlay, web dashboard, or desktop app). Each has a different toolchain, color system, and edit workflow. See `references/hermes-ui-restyling.md` for the surface-identification decision tree.

2. **Locate the source file.** Extract 2-3 unique display strings from the UI element (from a screenshot or the user's description) and search the Hermes source tree with `grep -rn` across `/app/hermes-agent-src/` excluding `node_modules` and `tests`. Trace from data-generation layer (Python) to rendering component (TSX/vDOM/vannila JS). Confirm the exact file path before writing the prompt.

3. **Determine the rendering technology.** Each surface constrains how changes are made:
   - **TUI built-in overlays** (TSX in `ui-tui/src/components/`): Ink/React via `h()` createElement, no JSX, colors are theme tokens (`t.color.*`) not hardcoded hexes.
   - **TUI dock widgets** (`.mjs` user files): Same Ink/React stack, hot-loaded.
   - **Web dashboard** (`/app/static/`): Vanilla JS, CSS variables.
   - **Desktop app** (`apps/desktop/src/`): React with JSX.

4. **Analyze the visual problems.** From a screenshot, enumerate objective defects:
   - **Layout**: dead space, content density, alignment, wasted vertical real estate
   - **Color**: ambiguous fill direction (does green mean "remaining" or "used?")
   - **Typography**: label sizing, emphasis on key values (dollar amounts vs percentages vs descriptions)
   - **Semantics**: bar direction convention, action affordances (icon vs label, what is clickable)
   - **Accessibility**: contrast between filled and unfilled areas

5. **Write the prompt targeting the exact file.** Include:
   - Exact file path to the rendering component
   - Current visual state — the defects found in analysis
   - Desired visual state — concrete changes for each defect (more compact layout, reversed bar semantics, emphasized dollars, labeled refresh)
   - Anti-patterns — what it must NOT look like (ambiguous bar direction, dead space, flat color hierarchy)
   - Rendering constraints — theme tokens only, no feature changes, no state or data-layer edits
   - Evidence — `git diff` output, screenshot-on-restart verification

### Prompt Structure

1. Role — "senior frontend engineer familiar with Hermes's Ink/React TUI components"
2. Source file — absolute path to the TSX or rendering component
3. Current visual state — the objective defects found in analysis (screenshot reference)
4. Desired visual state — per-problem fix (layout, color, hierarchy, affordances)
5. Anti-patterns — what not to do (ambiguous bar fills, hardcoded colors, resizing on tick, adding features)
6. Constraints — theme tokens only, no data-layer changes, no new capabilities
7. Evidence — `git diff`, type-check pass, relaunch screenshot

### Pitfalls

1. **Locating the wrong surface.** The Usage card in the Hermes TUI is NOT a TUI dock widget — it is a built-in overlay component (`UsageBars` in `overlayPrimitives.tsx`). Searching in `~/.hermes/tui-widgets/` will not find it. Confirm the surface before writing anything.
2. **Assuming hardcoded colors are OK.** All Hermes TUI components use theme tokens (`t.color.*`). A restyling prompt that says "use hex #00ff00" will be rejected by review. Specify theme-token mapping.
3. **Adding features without being asked.** Restyling means changing appearance, not scope. The prompt must explicitly forbid adding capabilities, state, or data-fetching behavior.
4. **Describing instead of specifying.** "Make the layout more compact" is too vague. Give a target: "Reduce card height to 12 rows maximum, inline the API key totals next to the bar instead of stacking below it."
5. **Only searching one codebase.** Hermes has four rendering surfaces (TUI overlays, TUI dock widgets, web dashboard static, desktop app). If a search of `ui-tui/src/` comes up empty, check `apps/desktop/` and `/app/static/` before concluding the element is unlocatable.

### Key difference from other prompt types

Unlike from-scratch prompts (build a new thing) and repo-aware prompts (add a feature to existing code), restyling prompts:
- Edit an EXISTING component that the user did NOT create
- Change appearance only, not behavior
- Must work within the existing component's rendering constraints
- Require surface-identification before file-location
- The user cannot approve a pull request — the change goes into the tool's source tree

## Code-Review (Read-Only Audit) Prompts

When the user asks for a review prompt for an existing repo ("code view", "review this repo", "audit this branch"), use the read-only review pattern: orient via local checkout or `gh repo view`, read the repo's AGENTS.md/README/CONTEXT for real test commands and vocabulary, scope to branch diff + named security surfaces (network bound­ary, credentials, file handling, process lifecycle, shell-out/SSH quoting, capability manifest, XSS sinks), require evidence-or-silence and a severity-keyed findings table, forbid fixes, deliver one fenced block in chat.

See `references/code-review-prompt-pattern.md` for the full authoring workflow and report contract.

## Common Pitfalls

1. **Adding generic VCS boilerplate.** Do not mention commits, PRs, pushes, branches, or Git commands unless requested. It distracts from a feature handoff and can violate a user's desired prompt style.
2. **Client-only authorization.** A hidden button or client redirect never replaces server authorization and data-query scoping.
3. **Inventing role names.** Use repository roles; explicitly map user-facing labels only when confirmed.
4. **Overwriting in-progress work.** If existing feature files are present, direct the implementer to inspect and complete compatible work rather than recreate it wholesale.
5. **Dispatching a build prompt when the feature already exists.** Before writing any prompt, search the repo for the requested feature — it may live under a different name, widget, or directory. A build prompt for something already present duplicates code and creates maintenance debt. Extend what works; don't rebuild.
6. **Over-specifying unverified architecture.** Do not name files, commands, table fields, or middleware that read-only orientation did not establish.
7. **Test theater.** Require direct tests of actual routes, middleware, rendering, and queries where practical—not only helper-function tests.
8. **Fragmented revisions.** When the user changes a prompt requirement, issue a new complete canonical prompt.
9. **Writing the prompt to a file.** The finished prompt is a chat artifact: print it in one fenced code block for copy/paste. By default, never save it to disk unless the user explicitly asks for a file — Liam has corrected this directly ("always print out a prompt, don't put it in a file, just print it in chat").**Exception:** save to disk when the prompt doubles as a durable delegation contract for a downstream agent (e.g. a `delegate_task` subagent reads the file as its primary instruction source). In that case, print in chat AND save to file — the file gives the worker a stable reference it can re-read, and the chat copy gives the user a readable artifact. The print-only rule applies only to prompts consumed by humans or remote coding agents that are handed the prompt through stdin or a chat session.
10. **Dispatching a prompt without user asking for execution.** A prompt written and printed in chat is the deliverable — do NOT also dispatch a coding agent (Claude Code, Codex, delegate_task) to implement it unless the user explicitly says "do it", "implement it", "execute this", or equivalent. "Give me a prompt for X" means deliver the prompt text. "Give me a prompt for X and also do it" means deliver AND dispatch. When in doubt, deliver the prompt and stop — the user can ask for execution in follow-up.

11. **Asking questions the user pre-committed not to answer.** When the user says "I won't be able to answer questions" or "figure it out", every prompt must embed all decisions and contain no requests for clarification. Asking anyway wastes the prompt and breaks the autonomous pipeline.

12. **Missing grill decisions.** If a grilling session preceded this prompt but the decisions are not reflected in the requirements, the implementer will silently pick defaults that contradict the user's choices. Before finishing the prompt, re-read the grill transcript and confirm every stated decision maps to a prompt requirement.

13. **Assuming the user's description maps directly to what exists.** A toggle that operates in both directions may not match a user who asks for "a way to X" — they may not realize the toggle already does X. Showing the existing behavior and clarifying intent before writing prevents wasted modification prompts and silent scope gaps. The pre-check principle "extend what works, don't rebuild" applies only after the user confirms the existing behavior covers their need.

## Verification Checklist

- [ ] One complete copy-pasteable prompt is present.
- [ ] The feature objective and access matrix exactly match the user request.
- [ ] **If a grilling session preceded this prompt: every grill decision maps to at least one prompt requirement. Re-read the session transcript to confirm.**
- [ ] Repository-specific paths and conventions are evidenced or clearly framed as inspection tasks.
- [ ] Server authorization, query scope, direct API behavior, UI route protection, and navigation visibility are distinct.
- [ ] Tests cover both allowed and denied roles.
- [ ] The prompt contains no unrequested Git/GitHub or process boilerplate.
- [ ] No implementation, migration, deployment, or validation result is claimed unless actually performed.

## References

- `references/nomma-google-admin-prompts.md` — Session-proven shape for NOMMA Google Workspace admin coding prompts (GAM-vs-Admin-SDK choice, Education Plus SKU ID, OU path, low-ceremony safety vs full git ceremony, print-in-chat-not-file delivery preference).
- `references/scaffold-project-with-coding-agent.md` — Operational loop for driving a print-mode coding agent (claude -p) to generate a whole project: pre-create venv/deps, pre-resolve pinned versions, split into sequential runs, run in background, close with a fresh-venv gate; plus endpoint-introspection and dependency-landmine notes.
- `references/codex-exec-implement-from-spec.md` — Operational loop for driving the standalone **Codex CLI** (`codex exec`, 0.146.x) to implement from an authoritative spec + verification gate and iterate to green: exact invocation shape (`export CODEX_HOME`, `--skip-git-repo-check`, `-C`, no `--max-turns`), and the critical pitfall that a background `codex exec` is often killed with SIGTERM/exit 143 before printing completion — re-verify the gate on-disk yourself and never hand-edit codex output just because of a 143. Also covers parse-check and "no SDK assemblies loaded" extra gates.
- `references/build-frontend-from-spec.md` — Frontend variant: extract the design language (CSS tokens, component classes, monotone-cubic chart math) from a static "Direction" HTML reference using python regex when read_file flags it "binary"; confirm API shapes from backend schemas/routers + a boot/curl smoke test; two-phase run split using stub panels with a FIXED prop contract; verify `npm run build` emits `dist/index.html` yourself; multipart/FormData and scaffold-drift gotchas.
- `references/gui-app-from-plan-with-repo-push.md` — GUI/desktop build from a grill-plan + SSH-only private repo push.
- `references/read-only-audit-prompts.md` — Read-only audit prompt shape (dotfiles/configs): print the prompt in chat never to a file, orient on the repo's own AGENTS.md first, read-only hard rules, cited root-cause report contract.
- `references/system-setup-script-prompts.md` — Infra/OS setup script prompts (Arch Linux): grill decision tree first, idempotency + lockout-guard contract, AUR-helper bootstrap, service-disabled-by-default pattern, print-in-chat delivery.
- `references/from-scratch-build-prompt-pattern.md` — Greenfield project build prompts from grilled decisions: no existing repo, all design embedded from the grill, different structure than repo-aware prompts. Validated on the Linux parental-control build (2026-09-02).
- `references/from-spec-build-prompt-pattern.md` — Greenfield project build prompts from an existing authoritative specification: decision table extracted from the spec rather than from a grill session. Validated on the Resonance Ledger build-prompt session (2026-09-03).
- `references/docx-extraction.md` — Unzip-and-parse technique for reading .docx files when python-docx is unavailable; used to extract spec content for prompt authoring.
- `references/companion-verification-prompt.md` — Read-only verification prompts that audit a full application implementation against its spec: three-phase structure (static analysis → code review → independent test gate), criterion-to-test mapping, defect report output. Distinct from the dotfiles audit pattern.
- `references/code-review-prompt-pattern.md` — Standalone read-only review prompt for a whole existing repo (no spec): orient via local checkout or gh, branch-diff + security-surface scope, evidence-or-silence ground rules, severity-keyed findings table report contract.
- `references/pentest-prompt-pattern.md` — Authorized black-box pentest prompts for Liam's own app on a Kali lab: zero creds + earn admin (never hand test credentials), SSH toolbox fences, strong-password injection to kill default creds, report printed FULL in chat + one gh issue per finding (org repo needs `gh auth switch -u ldecareaux` first).
