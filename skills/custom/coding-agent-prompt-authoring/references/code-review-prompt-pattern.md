# Code-Review (Read-Only Audit) Prompts

Use when the user asks for a **review prompt** for an existing repo — "code view", "review this repo", "audit this branch": a from-scratch read-only review a coding agent will execute. Distinct from companion-verification (audits implementation against a spec) and read-only-audit (dotfiles/configs): this reviews a whole existing application repo, findings table + severity, no spec to check against.

## Authoring workflow

1. **Orient on the repo before writing.** Check for a local checkout (`ls /home/liam/Projects/`) first — faster and richer than GitHub API. If absent or unknown: `gh repo view <owner>/<repo> --json name,description,defaultBranchRef,primaryLanguage,isPrivate,languages`. The URL tag alone often extracts nothing — use gh, not web_extract, for GitHub repos.
2. **Read the repo's own contract files** — AGENTS.md, README.md, CONTEXT.md, docs/adr/ — and use them verbatim in the prompt (vocabulary comes from CONTEXT.md; README gives the real test commands).
3. **Derive test/validation commands from README or package manifests**, never invent them: `cargo test`, `npm test`, `tsc --noEmit`, `cargo clippy`. Bake the exact command strings into the prompt's EXECUTION section.
4. **Scope the review**: (a) branch diff vs default (`git diff main...HEAD` + `git log main..HEAD`) when the user is working on a branch, (b) named security-surface hotspots. Always name the current branch and local path in the prompt.
5. **Order security surfaces first** (blinds the reviewer to the right priorities):
   - network boundary: URL validation, TLS/origin binding, cookie handling, reconnect loops, parser edge cases (partial frames, oversize input, injection into parsed events)
   - credentials: Secret Service/keyring use, recovery paths, none in logs at any level
   - file handling: bounded reads, special files (devices, FIFOs, /proc, symlinks), path traversal, races between pick and open
   - process lifecycle/concurrency: leaked ownership, unbounded init, blocking calls on main thread, timeout coverage, shutdown ordering
   - shell-out/SSH quoting: every string reaching a shell or argv
   - desktop capability manifest (Tauri `capabilities/default.json`): grants no more than the frontend uses
   - frontend rendering of untrusted remote output: XSS sinks, secrets in exports
6. **Embed ground rules**: read-only authority; evidence-or-silence (every finding cites file:line + excerpt; every pass/fail claim cites the real command and its captured output); root-cause-over-symptom (check sibling call sites and report all); do not fix anything; do not ask the user questions — state assumptions in findings.
7. **Define the report contract**: VERDICT (CLEAN / CLEAN WITH NITS / DEFECTS FOUND) + severity-keyed findings table (critical = exploitable/data loss, high = wrong behavior in normal use, medium = wrong on edge cases, low = fragile, nit = style) + per-finding what/why/failure-scenario/minimal-fix + executed-command evidence tails + ranked missing-test list + per-commit branch assessment + assumptions.
8. **Deliver in chat** in one fenced block (Liam's standing print-not-file rule applies to prompts consumed by humans/remote agents).

## Pitfalls

- Do not let the reviewer re-litigate ADR-recorded design decisions — instruct it to flag deviations from them, not the decisions themselves.
- A review prompt that only lists "check for bugs" produces an unstructured opinion piece. The findings-table contract and named surfaces are what make it a review.
- Never claim in your own message that anything was found or fixed — the prompt is a handoff artifact; the executing agent's report is the evidence.
- If build/test fails during execution, the reviewer reports the failure as a finding; it must not fix it. State this in the prompt.
