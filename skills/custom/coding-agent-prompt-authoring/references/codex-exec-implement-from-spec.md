# Codex exec: implement-from-spec + gate + iterate

Operational loop for driving the **standalone Codex CLI** (`codex exec`, version 0.146.x) to
implement an authoritative spec, then prove it passes a test gate. Complements the other
spec-driven recipes in this skill (scaffold-project-with-coding-agent, build-frontend-from-spec)
for the codex-exec / verification-gate variant.

## The loop

1. **Agent reads the spec itself.** Put the spec's absolute path in the prompt; don't summarize
   it for the agent. Point at the target file list and hard constraints explicitly.
2. **Name the exact files to create** in the prompt (prevents drift / stray new files beyond the spec).
3. **Tell it to run the exact verification command** (e.g. `pwsh ... Invoke-Pester ...`) and
   iterate on failing tests until the gate is green.
4. **Independently re-run the gate yourself** on the resulting on-disk files. Do not trust codex's
   word that it passed — verify.

## The CODE-X invocation shape (codex 0.146.x)

- Must `export CODEX_HOME=/home/liam/.codex` first (sandboxed Hermes HOME breaks `~/.codex` auth →
  "Not logged in" / 401 even though the user logged in).
- Flags that work: `exec`, `--sandbox danger-full-access`, `--skip-git-repo-check`, `-C <dir>`.
- **Do NOT pass `--max-turns`** — codex 0.146.x rejects it as invalid. (Some other agents/versions
  use it; codex 0.146.x does not.)
- Run long builds in background with `notify_on_complete=true`; give a generous-but-bounded timeout.

## Critical pitfall: background exec dies with SIGTERM / exit 143

A long `codex exec` in background is frequently **killed by the supervisor with SIGTERM
(`CODEX_EXIT=143`)** before codex prints its final "completed" message. **This is the supervisor
cutting the process off, NOT a codex failure** — codex's file writes and its own internal test
iterations usually completed first.

Recovery / proof procedure:
1. Grep the codex log for its own gate output: `grep -E "Tests (Passed|Failed|completed)" <log> | tail`.
   A passing line there (e.g. `Tests Passed: 10, Failed: 0`) confirms codex reached green internally.
2. List the created/dirty files to confirm they exist on disk.
3. **Re-run the verification gate yourself** on the current on-disk state. If it passes, the work is
   done — the 143 is irrelevant to correctness.
4. Only if the on-disk state still fails should you resume/re-run codex to fix the remaining tests,
   then re-verify.

Never "fix" codex's output by hand-editing out-of-band merely because of a 143 — re-run the gate
first. If a background process is killed by the runtime despite notify_on_complete, just re-verify
directly rather than assuming partial failure.

## Extra gates worth running for a script deliverable

- Syntax parse: `pwsh -NoProfile -Command "\$null = [System.Management.Automation.Language.Parser]::ParseFile('<file>',[ref]\$null,[ref]\$err); if(\$err){\$err}else{'PARSE OK'}"` —
  note the mandated one-liner may print a benign `InvalidOperation: [ref] cannot be applied...`
  line before `PARSE OK`; that's a shape artifact, not a parse error (read `PARSE OK` / empty `$err`).
- For mock-tested code that must never touch a live service: assert **no real SDK assemblies load**
  during tests, e.g. PowerShell `[AppDomain]::CurrentDomain.GetAssemblies() | Where-Object
  { $_.GetName().Name -like 'Google.Apis*' }` returns empty. This proves the mocks aren't
  accidentally loading real libraries.
- Secret scan of the deliverable (grep for token/client-secret patterns) when the spec forbids
  hard-coded secrets — expect only the redaction-regex / test-sentinel constructs, no real values.
