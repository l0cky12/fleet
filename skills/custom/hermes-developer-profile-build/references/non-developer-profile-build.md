# Non-Developer Profile Build (Work Email Manager) — worked example

A full org-run of the hephaestus build pipeline for a **productivity** profile
(`work-email-manager`, draft-only Gmail assistant for `ldecareaux@nomma.net`).
Use as the template for building NON-coder specialist profiles (email, triage,
advisory, productivity) via hephaestus. All steering decisions were locked by
grill-me before any dispatch.

## Durable facts not elsewhere in this umbrella

### 1. The installed `.env` lands at the PROFILE ROOT, NOT `config/`
After `hermes profile install`, the runtime env file is:
`/home/liam/.hermes/profiles/<name>/.env`
(not `<name>/config/.env`). Inspect key NAMES only, never values:
`sed -E 's/=.*/=<redacted>/' <name>/.env`. The committed template stays at
`<repo>/.env.EXAMPLE` and `<repo>/config/.env.EXAMPLE` — those only document the
var name and must never contain credentials.

### 2. Enabled-skills check vs. on-disk catalog — use `skills list --enabled`
`find <name>/skills -name SKILL.md` returns the FULL bundled catalog that ships
with every profile (75+ skills even when only 4 are meant to be active). This is
misleading. The authoritative check is:
`hermes -p <name> skills list --enabled | grep -iE "<the 4 intended names>"`
Expect them tagged `local / enabled`. Do NOT trust a tree walk to prove enablement.

### 4. Profile naming convention — single-word lowercase
All existing profiles use a single lowercase word: `forge`, `vista`, `oracle`,
`aegis`, `anvil`, `scribe`, `wazuh`, `hephaestus`, `wiki-researcher` (hyphenated
only because `wiki` + `researcher` is two distinct domains). When grilling for
a NEW profile, if the user proposes a hyphenated or multi-word name, flag the
convention and recommend the single-word form. Examples of what to correct:
`wazuh-advisor` → `wazuh`, `ad-cs-helper` → `adcs`, `papercut-manager` →
`papercut`. The build-task spec file then follows `<name>-build-task.md`.

### 3. Approve-then-promote install flow (user requirement: approval-gated install)
- hephaestus builds + smoke-tests as a **throwaway** `<name>-test` staging profile.
- Orchestrator independently verifies artifacts and security, then the user
  approves the REAL install.
- A SECOND hephaestus dispatch performs the promotion: install as real `<name>`,
  wire the runtime env, then `hermes profile delete <name>-test` to clean up.
- Verify no other profile was touched by diffing `hermes profile list` before/after.

### 4. Draft-only / no-send email-profile safety design (Q2 resolution pattern)
The reusable boundary for any "draft first, never send" assistant:
- **Never send** — non-negotiable, no approval can override (`messages.send`/
  `drafts.send` forbidden in SOUL/AGENTS/skill).
- **Trash/move-to-label** — only with explicit per-action approval (propose-then-apply).
- **Permanent delete / empty-trash — never**, regardless of approval. Hard-refuse.
- Every response ends with a status block: `[READ]` / `[PROPOSED]` / `[CHANGED]` /
  `[NOT SENT]` so the user always knows nothing was sent.
- House style: "Ms./Mr. LastName" greeting, sign-off "Liam Decareaux, NOMMA IT",
  drafts marked DRAFT, mandatory `ai-writing-detection` humanizer pass before any
  draft is shown.

### 6. Mid-build billing/credit failure — recover by verifying on disk, not self-report
A hephaestus background dispatch can die partway with an OpenRouter **402
"billing exhausted / more credits or fewer max_tokens"** after ~19 API calls and
~5 minutes. The child marks the task completed but did NOT finish. Never treat
that report as done:
- `search_files pattern='*' path=/home/liam/Projects/<name>/` — see exactly what
  landed (often repo shell: SOUL.md, AGENTS.md, config.yaml, distribution.yaml,
  persona/, docs/ — but NO skills, NO smoke tests).
- **A recurring hephaestus quirk: it creates the skill folder trees but leaves
  them EMPTY.** `work-email-triage/` existed with only an empty `references/`
  dir and NO `SKILL.md`, while SOUL.md/AGENTS.md promised its triage conventions
  + humanizer checklist. A profile that ships with a referenced-but-empty
  bundled skill trips on a missing reference on first session.
- Because the token is bound by path (fact 5), its scopes are audit-able BEFORE
  the build finishes: confirm `gmail.modify` present and `gmail.send` ABSENT so
  the "never send" claim is enforced at the auth layer, independent of the prompt.
- Recovery: present the partial repo to the user honestly (don't paper over the
  wake), then when credits are topped up re-dispatch hephaestus to (a) fill the
  empty bundled skill(s) with real SKILL.md + humanizer content and (b) run the
  read/draft/boundary smoke tests. The LIVE install still waits for user approval.

### 5. Token reuse by path, never by value
Reuse an existing functional token (e.g. `google_token_work.json` with
`gmail.modify`) via an env var pointing at the path (`GOOGLE_TOKEN_WORK=...`).
The committed `.env.EXAMPLE` documents the var NAME only. The runtime `.env` is
user-owned and gitignored. For smoke tests, only READ operations are allowed
against the real token — no writes/moves/tags/sends.

## Verification checklist used (all real CLI output)
- `hermes profile list` → real `<name>` present w/ correct model.
- `hermes profile show <name>` → Model, `.env: exists`, Distribution version.
- `hermes -p <name> skills list --enabled` → exactly the N intended, local/enabled.
- `find <name>/cron -type f | wc -l` → 0 (any scheduled capability stays disabled by default).
- Secret scan of repo AND installed profile (grep client_id / refresh_token /
  `AIza` / client_secret) → only method-name false positives
  (`Flow.from_client_secrets_file`, `.refresh_token`), never real values.
- Staging `<name>-test` dir absent after promotion.
