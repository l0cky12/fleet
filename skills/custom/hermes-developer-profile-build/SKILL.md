---
name: hermes-developer-profile-build
description: "Build a Hermes developer profile via hephaestus."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [hermes, profiles, hephaestus, build-task, delegation, model-config]
    related_skills: [grill-me, hermes-profile-engineering, evidence-backed-hermes-audits]
---

# Hermes Developer Profile Build

Use when the user asks to "build/create/make" a NEW Hermes specialist developer
profile (coding agent) from a role spec — e.g. a frontend, backend, or other
single-domain coding agent. This is the orchestrator-side workflow that drives
the `hephaestus` create-only profile. Bundle these steps together; skip the
ones not applicable.

## When this fits vs. alternatives

- Fits: a new coding-agent profile (Forge, Vista, ...) with a role, working
  rules, skills, MCP, and a delegation order.
- `hermes-profile-engineering` (bundled) covers the *lean profile design*
  details (SOUL structure, config shape). Use it as the content reference.
- This skill covers the *orchestration pipeline*: grilling, spec drafting,
  review gate, dispatch to hephaestus, and validation.

## Pipeline

1. **GRILL FIRST** — profile building is a medium/large project. Load `grill-me`
   and interview ONE question at a time, each with a recommendation, before any
   dispatch. Do NOT plan/build until the user confirms shared understanding.
   Resolve the genuinely open branches: build path, MCP set, model chain, scope.
   Do not re-ask what the spec already fixes or what you can discover.

2. **DISCOVER the sibling baseline** — inspect a recently-built sibling profile
   as the structural template. Read its `SOUL.md`, `config.yaml`, `profile.yaml`,
   and `skills/` layout. Copy the proven config shape (`_config_version`, toolsets,
   approvals/security flags), not just the intent. Example: the `vista` profile is
   the canonical sibling for backend/frontend developer agents.

3. **PIN EXACT MODEL SLUGS, don't guess** — before writing the spec, confirm the
   model IDs exist via a profile's cached OpenRouter catalog:
   `search_files pattern='<model-id>' path=/home/liam/.hermes/profiles/<any-prof>/cache/openrouter_model_metadata.json`
   This returns the exact current slugs (e.g. `deepseek/deepseek-v4-flash-0731`,
   `deepseek/deepseek-v4-pro`). Ask the user which chain they want, then lock the
   verified slugs into the spec. Never hard-code an obsolete slug.
   **Profile model vs. delegation model are independent.** The profile's own
   Hermes model (OpenRouter slug) is a separate axis from coding-CLI delegation
   targets (Codex CLI, Claude Code). When the user names a Codex CLI model
   (e.g. `codex/openai-gpt5.6-terra medium`), route it as a delegation target
   via the CODEX_HOME alt-model pattern — do NOT try to set it as the profile's
   own Hermes model. Document both axes in separate spec sections: the Hermes
   model (cheap, for quick orchestration/query turns) and the delegation model
   (heavy, for domain reasoning work).

4. **WRITE a build-task spec** (the delegation contract) — a standalone `.md`
   at `/home/liam/Projects/hermes-agent/<name>-build-task.md` mirroring a known-good prior
   spec (`vista-build-task.md`). It MUST be self-contained for hephaestus and
   cover: objective, exact profile layout, SOUL.md structure, config.yaml model/
   tools/MCP, .env secret handling, profile.yaml description, exact skills list,
   external CLI wiring (Codex/Claude Code delegation order), model verification,
   validation gates (`config check`, `doctor`, `<NAME>-OK` smoke test, `profile
   list`), and a CREATE-ONLY guard (never modify existing profiles).
   Include the credential quirk: copy OPENROUTER_API_KEY from the **orchestrator**
   `.env` (global ~/.hermes key is dead/401), GITHUB_TOKEN from oracle, perms 600.
   **Naming: profile name MUST be single-word lowercase** to match existing
   profiles (forge, vista, oracle, aegis, anvil, scribe, wazuh, ...). If the
   user proposes a hyphenated or multi-word name (`wazuh-advisor`), flag it
   during grilling and recommend the single-word form before the spec is
   drafted. The spec file name follows the pattern `<name>-build-task.md`.

5. **REVIEW GATE** — present the spec and get explicit approval before dispatch.
   Everything after grilling is still "no act until confirmed."

6. **DISPATCH to hephaestus** — run in background with notify. You MUST use the
   `chat` subcommand with non-interactive flags; a bare prompt is rejected:
   `hermes --profile hephaestus chat -q "Read the file <abs path> in FULL and execute the build and validation end-to-end exactly as specified. You are HEPHAESTUS, the create-only profile builder: create the new '<name>' profile only, never modify/disable/delete existing profiles. Report back per the spec's report section with real validation output. Do not print any secret values." -Q`
   Use `background=true` + `notify_on_complete=true`.

   **The CLI must actually run.** Before any dispatch, confirm `hermes profile
   list` returns profiles. If the shim errors with "no dependency environment
   committed" or venv `.so` startup failures and `pm repair` did not fix it,
   run the CLI from a healthy install venv instead: `ls -d
   /home/liam/.hermes/installs/*/environments/*/venv`, pick one whose
   `bin/hermes --version` succeeds, verify `profile list` through it, and
   dispatch with `$VENV/bin/hermes ...` in place of the shim. Verify first;
   never re-invoke a dead shim hoping it healed.

6a. **CONSENT-GATED SOUL.MD** — hephaestus may NOT write SOUL.md. The
   profile's `config.yaml`, `profile.yaml`, `skills/`, and `.env` all land from
   the subagent, but the SOUL.md write is blocked by a consent hook on
   agent-instruction files. After hephaestus returns:
   
   a. Check that SOUL.md exists. If missing (expected), the consent hook was active.
   b. Read the spec's SOUL.md section and write the file yourself (`write_file`).
      **You need active user approval.** The consent hook sends an approval prompt
      that times out if the user is away. Ask explicitly with a `clarify` call
      naming the exact file before attempting `write_file`. One approval covers
      one named target — batch the SOUL.md write with any simultaneous roster edits
      under separate clarify entries.
   c. After the write lands, verify on disk (size, parse valid).
   
   **Roster update is part of the profile build.** Once SOUL.md is written:
   - Add the new profile line to orchestrator SOUL.md (roster section, backup first).
   - Add the row to the dispatch-skill roster reference
     (`hermes-orchestrator-dispatch/references/current-specialist-roster.md`).
   - If any overlapping-domains table exists, update it too.
   These edits are also consent-gated if they touch SOUL.md; group with the main
   approval question.

7. **EVALUATE, don't trust** — verify hephaestus's self-report independently:
   confirm the files exist (SOUL.md, config.yaml, profile.yaml, .env, skills/),
   the configured model IDs, the MCP servers wired, and that `<profile list>`
   shows the new profile. Require real command output, not paraphrases.

## Pitfalls

- Do NOT dispatch profile work to a general subagent — route to the `hephaestus`
  create-only profile.
- Do NOT edit bundled skills like `hermes-profile-engineering`; treat them as
  read-only references.
- The DISPATCH command MUST include the `chat` subcommand and `-Q`:
  `hermes --profile <name> chat -q "<query>" -Q`. Invoking
  `hermes --profile <name> "<prompt>"` (no `chat`) fails immediately with exit
  code 2 ("invalid choice") — nothing runs. The failure is argument parsing on
  the orchestrator's side, so just fix the invocation and re-dispatch; no
  partial state is created.
- If the user changes a requirement WHILE the build is in flight, kill it before
  profiling files land, amend the spec, and re-dispatch fresh. Safe to kill if
  hephaestus is still in read/planning (no `profiles/<name>/` dir created yet).
  Reusing an existing proven skill (e.g. copy `claude-code` into the new
  profile) beats reinventing it in the spec.
- Verify model slugs against the cache; guessing a slug (e.g. a wrong snapshot
  date) produces a profile that fails `doctor`/smoke test.
- The model chain for the profile's OWN Hermes model is independent of the coding
  CLI delegation models (Codex/Claude Code). Keep them in separate spec sections.
- Keep the SOUL.md 500-800 words; the user rejects "back-end textbook" bloat.
- **Mid-build billing/credit failure leaves a PARTIAL repo — verify on disk,
  don't trust the self-report.** A hephaestus background run can die partway
  with an OpenRouter 402 / "billing exhausted" error after ~20 API calls. The
  child reports status, but it did NOT finish. Never treat an incomplete report
  as done: stat the actual repo (`search_files pattern='*' path=.../`), confirm
  which files landed, and — critically — confirm every skill referenced by
  SOUL.md / AGENTS.md / config actually exists WITH content. hephaestus often
  creates the folder skeleton but leaves `skill/` empty (no SKILL.md), while
  SOUL/AGENTS promise its behavior (e.g. a humanizer checklist or triage
  conventions). A profile that ships with an empty bundled skill trips on a
  missing reference on first session. Check each referenced skill dir has a
  real SKILL.md before presenting anything for approval. Re-dispatch hephaestus
  (top up credits) to fill the gaps + run smoke tests.
- **Boundary can be enforced at the AUTH level, not just the prompt.** For
  draft-only/no-send email profiles, verify the work token's scopes: if it holds
  `gmail.modify` but NOT `gmail.send`, the token physically cannot send — the
  strongest form of the "never send" guarantee. Confirm the actual scopes on the
  referenced token before telling the user the boundary is safe.
- **Post-build, audit the new profile's `.env` for least privilege — hephaestus
  will over-copy.** It copies the ENTIRE source orchestrator `.env` (Matrix
  homeserver+password, GOOGLE_API_KEY, WIKI_PATH, etc.), not just the spec'd
  OPENROUTER_API_KEY. After the build, verify the new `.env` holds EXACTLY the
  intended keys and trim the extras (leave OPENROUTER_API_KEY, drop Matrix/
  Google/Wiki, which are inert without a gateway but widen the secret surface).
  gzip-safe: `sed -E 's/=.*/=<redacted>/'` to inspect key names only (never
  print values) while iterating.
- **Consent hook blocks SOUL.md writes even for you.** The user must be
  present and click approve in the UI. If the approval dialog times out, the
  write silently fails (`write_file` returns success but the hook hangs until
  timeout). Ask explicitly with a `clarify` call before attempting the write;
  one question naming the exact file paths covers the approval. Without active
  user presence, the profile build completes with no SOUL.md — the profile is
  unusable until placed.
- **GITHUB_TOKEN is often left out, paused for manual approval.** hephaestus
  commonly reports it as "pending" rather than adding it. Confirm the token is
  actually present; if not, append it explicitly after the build (copy the line
  from the oracle `.env`) and re-run `hermes --profile <name> doctor` to confirm
  "GitHub token configured" rather than the 60 req/hr unauthenticated warning.
  This is a secret/config change, so get explicit user approval first.
- **A broken hermes CLI shim is not a dead end — a healthy install venv is the
  fallback.** "no dependency environment committed" or a cryptography `.so`
  mapping failure on `pm repair` means the shim's recorded environment is
  unexecutable, but sibling install copies usually work. Locate via
  `ls -d /home/liam/.hermes/installs/*/environments/*/venv`, sanity-check
  `bin/hermes --version` and `hermes profile list`, then run the dispatch from
  that binary. The gateway/CLI work is separate from the shim's env.
- **Interactive-only delegation auth (Codex ChatGPT OAuth, etc.) blocks nobody
  but the user — never block the build on it.** Wire the delegation parameters
  (model, reasoning, sandbox) into the build-task spec, add a validation gate
  that reports `codex login status` verbatim, mark the gate UNVERIFIED-
  PENDING-AUTH, and verify after the user logs in. Do NOT silently substitute
  an OpenRouter/other provider when the user explicitly chose the interactive
  auth path — disclose and stage, don't swap.
- **A new profile's HOME is not the orchestrator's: tools installed under the
  orchestrator home (`.local/bin`, `~/.npm-global`, venvs under the profile
  home) are invisible to the new profile.** Provision a shared dir
  (`/home/liam/.hermes/tools/<area>/bin`) and symlink each binary there with
  ABSOLUTE source paths — PATH/`command -v` state does not persist between
  terminal calls, so nothing resolves by name in a later fresh shell. Reference
  the stable shared path in the new profile's SOUL/skills. See
  `references/toolchain-provisioning.md`.

## Support files
- `references/build-task-pattern.md` — concrete build-task recipe with exact
  slug calls, dispatch command, validation gates, and the credential quirk.
- `references/third-party-skill-sourcing.md` — safety-gated checklist for adding
  an external (GitHub) skill to a profile: license/repo-health verification, the
  "install SKILL.md ruleset only, never the upstream hooks" rule, and the
  ponytail worked example. Consult when the spec includes a skill from a repo.
- `references/non-developer-profile-build.md` — worked example for building
  NON-coder specialist profiles (email, triage, advisory, productivity) via
  hephaestus: where the installed `.env` actually lands (profile ROOT, not
  config/), the enabled-vs-on-disk skills disconnect (`skills list --enabled`,
  not a tree walk), the approve-then-promote `<name>-test` install flow, and the
  draft-only/no-send email-profile safety boundary. Consult for any non-
  developer hephaestus build.
- `references/toolchain-provisioning.md` — non-root install + sharing of
  analysis tooling for specialist profiles (semgrep/osv-scanner/actionlint/
  node/Playwright), the stable symlink-dir pattern, Codex-as-npm-script + the
  pending-auth gate, and the spec shape for security/offensive profiles.
  Consult when the build needs local scan/test tools the target profile will run.
