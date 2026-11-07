# NOMMA Google Workspace Admin Coding-Agent Prompts

Session-proven conventions for drafting coding-agent prompts that build Google
Workspace admin tools in the `NOMMA-SCRIPTS` repo. Third application of this
pattern (Bash offboarding, GAM bulk offboarding, PowerShell Admin-SDK license
removal) — treat it as the canonical shape.

## Canonical template to mirror

`bash/google-workspace-snipeit-offboarding-agent-prompt.md` in the
`NOMMA-SCRIPTS` repo is the reference-grade prompt. Structure it the same way:

1. "Build a safety-first ... tool" opener.
2. Repo + git delivery requirements (enter clone, report `git status --short` /
   `branch --show-current` / `remote -v`, make a topic branch, never touch the
   default branch).
3. Exact target path.
4. **Build-only/mocks-only safety boundary** — no live Google, no real
   credentials, placeholder addresses only.
5. Acceptance behavior.
6. Per-user fail-safe with **aggregate exit code**.
7. Validation/tests + report format + delivery-report fields.

## Recurring decisions (ask, don't assume)

- **GAM vs Admin SDK/API.** The user may prefer a PowerShell `.ps1` using the
  Google Admin SDK / `Google.Apis.Auth` with **no GAM dependency** (OAuth2 app
  credentials / installed-app flow, not service account). Offer the choice.
  Do not default to GAM just because other NOMMA scripts use it.
- **License scope.** "Remove ONLY the Education Plus SKU; leave every other
  assigned license untouched." Education Plus SKU ID =
  `Google-Apps-For-Education-Plus` (resolve against the Licensing API; report
  users with no Edu Plus as "already clean", not as errors).
- **OU target.** `/NOMMA.net/zMisc/Inactive` → OU path string
  `NOMMA.net/zMisc/Inactive`.

## Safety/ceremony level

- **Dry-run by default; explicit `-Apply` flag + one confirmation prompt.**
  The user accepts __low ceremony__ for these (safe admin session, single
  confirm, no plan-hash) — do NOT impose the heavier plan-hash ceremony from
  the Bash offboarding prompt unless asked.
- **Full git ceremony retained:** build-only with mocks, topic branch, commit,
  push to `origin` (NOMMA-SCRIPTS), report branch/SHA, never run against live
  Google, never open a PR unless asked, never use/store credentials.

## User preference: deliver the prompt in chat

Despite the repo storing saved `.md` prompt templates, the user's stated habit
is **print the prompt text in this chat; do NOT save it to a file**. Ask which
they want (repo `.md` vs in-chat vs both) — default to in-chat unless they opt
to save.

## Suggested path for a new PS tool

`powershell/Google-Admin/<Verb>-<Noun>.ps1` mirroring the `powershell/`
category-folder + README convention.
