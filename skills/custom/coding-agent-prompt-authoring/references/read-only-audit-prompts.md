# Read-Only Audit Prompts (dotfiles and configs)

Session-proven shape for "build me a prompt to audit my dotfiles/configs for bugs, deep-research each root cause, read-only" (2026-08-27, Liam's Stow/Hyprland dotfiles at /home/liam/Area/dotfiles).

## Delivery preference (user-corrected)

- PRINT the finished prompt in chat inside one fenced code block. Do NOT write it to a file first. The user said: "always print out a prompt, don't put it in a file, just print it in chat." This applies to all prompt-authoring work, not just coding-agent prompts.

## Workflow that worked

1. Orient BEFORE writing the prompt: read the target repo's own AGENTS.md/README/.gitignore so the prompt encodes the repo's existing rules (repo paths authoritative, never live ~/.config, generated-vs-source distinction, no assumed live session). This makes the generated prompt non-generic.
2. Check which Hermes profile is "right" for the task (user asked to "use the right profile"): for read-only audit-with-research work, recommend deep-researcher (best fit — read-only discovery + cited research) or debugger; state the reasoning briefly.
3. Follow the umbrella SKILL.md structure: Role → Target + repo-rule orientation → numbered workflow (orient, inventory, static checks, semantic review, deep research per issue, report format) → hard rules.
4. Static-check list that fits a shell/config repo: bash -n, shellcheck (with bash -n fallback if not installed), python3 -m json.tool, Hyprland/Hyprlang syntax review, stow-package list vs README, dangling references (missing binaries, hardcoded absolute paths, unquoted vars, missing command -v guards).
5. Report contract per finding: file:line, severity (Critical/Important/Notable — matches Liam's vault <mark> tier colors), defect, root cause WITH citation, fix as diff-style snippet labeled "PROPOSED — NOT APPLIED", safe verification plan. Plus severity-sorted summary table, cosmetic/ignore section, and "could not check" list.

## Hard rules that make it read-only (include all)

- No writes, no stow, no git add/commit/checkout, no hyprctl dispatch, no systemctl restart/reload, no script execution, no file creation — even "obvious cleanups". Allowed commands are read-only: bash -n, shellcheck, json validation, git status/diff --check, command -v, man, cat/grep.
- Unconfirmed root causes must be labeled "HYPOTHESIS — needs live verification", never asserted.
- Hardcoded secrets: report file+line only, never print the value.

## Pitfall: codex read-only sandbox blocks file writes

When the audit prompt will be executed via `codex exec --sandbox read-only` (as with all audit/review dispatches), the sandbox denies ALL file writes including `/tmp/`. A prompt that says "Save the report to /tmp/audit.md" will fail silently — codex reports success but the file is never written. The report is only available in stdout.

**Fix in the prompt:** Specify stdout delivery: "Print the full report in your final message." Never specify a file output path in a prompt destined for a read-only sandbox.

The orchestrator must extract the deliverable from the codex log, not from a file path. Do this by writing the prompt to a file (e.g. `/tmp/dft-run/pN-<name>.md`), feeding it via `$(cat ...)` to codex exec, and after codex completes extracting the stdout from the log file.
