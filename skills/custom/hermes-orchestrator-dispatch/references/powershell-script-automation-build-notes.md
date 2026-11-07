# PowerShell script-automation build notes (validated)

Companion to §3c ("Driving Codex for a PowerShell / script automation build"). Real-world
lessons from a Snipe-IT bulk soft-delete tool delivered via Codex-subagent on 2026-08-11.

## Sandboxed-HOME `PSModulePath` trap — Pester is installed but `NO_PESTER`
A Hermes orchestrator shell runs pwsh under a sandboxed `HOME` (e.g.
`/home/liam/.hermes/profiles/orchestrator/home`), so its default `PSModulePath` is sandbox-local
(`~/.hermes/.../home/.local/share/powershell/Modules:...`) and does NOT include the real user's
modules. Result: `Get-Module -ListAvailable Pester` returns nothing and you wrongly conclude the
framework is missing — the §3c preflight would then reinstall it needlessly (or the Pester gate
throws `Cannot call method on null`).

Before installing anything, check the REAL user's module dir:
```bash
ls /home/liam/.local/share/powershell/Modules/            # Pester/6.0.1/ present?
```
Fix the gate run (don't reinstall) by prepending the real path in the same pwsh invocation:
```powershell
$env:PSModulePath = '/home/liam/.local/share/powershell/Modules:' + $env:PSModulePath
Import-Module Pester   # confirm: (Get-Module Pester).Version
```
Recognize this host's signatures: real modules live under `/home/liam/.local/share/powershell/Modules`
(Pester 6), while the sandbox profile home typically only has `Microsoft.Graph.*`. Only fall through
to `Install-Module Pester -Scope CurrentUser -Force` when the real-user dir is truly empty.
Generalize: when a gate tool "isn't found" in a sandboxed-HOME shell (`NO_PESTER`, `codex` not on
PATH, etc.), first re-run it with the REAL home's env (`HOME=/home/liam`) or real
module/PATH dir exported BEFORE trusting the "missing" verdict.

## Windows execution footgun: `powershell` (5.1) vs `pwsh` (7)
Delivery on a stock Windows box defaults to Windows PowerShell 5.1. A script authored for PS7
(`#Requires -Version 7.0`, `Set-StrictMode`) fails on 5.1 with cryptic .NET errors such as:
`[System.IO.Path] does not contain a method named 'IsPathFullyQualified'.`
Root cause: `[System.IO.Path]::IsPathFullyQualified()` (and other .NET Core-only APIs) do not
exist in .NET Framework bundled with 5.1. It is a HOST problem, not a script bug.

Lessons:
- Check for `pwsh` before assuming the runtime; `winget install --id Microsoft.PowerShell`.
- Never weaken the script to 5.1 just because 5.1 is present; run via `pwsh -NoProfile -File`.
- If you want a friendlier error, guard with a `if ($PSVersionTable.PSVersion.Major -lt 7) { throw }`.
- `export VAR=...` is bash, not PowerShell — users coming from Linux will paste it and get
  "term not recognized". Give `$env:VAR='...'` (session) and
  `[Environment]::SetEnvironmentVariable('VAR','...','User')` (persistent).
- `$env:VAR` does not carry across terminal windows; must be set in the SAME session.

## Excel-exported CSV comma pollution
"Headerless single-column CSV" from an Excel "Save As CSV" produces rows like `0016171,,,,,,,,
` (ID plus trailing comma-empty columns), and may quote fields. A parser that trims the whole
line as the ID feeds `0016171,,,,,,,,` to the API → all "not found". Fix: per non-blank line,
trim `\r`, SPLIT on `,`, take the FIRST field, strip surrounding quotes+whitespace, skip empties.
Preserve leading zeros (CSV commas are the real trap; Excel also strips leading zeros unless the
column is explicitly Text, not just a display format).

## API rate limiting (429) — must handle in bulk tools
Bulk API scripts that fire one request per row get throttled (Snipe-IT returns 429 with
`retryAfter` seconds in body + `Retry-After` header). A no-backoff loop turns a large input into
hundreds of 429 errors and near-zero real results. Add:
- pacing between requests (`Start-Sleep`), configurable;
- retry-on-429 honoring `retryAfter` (body field > header > exponential fallback) with jitter and
  a max-retry cap;
- keep the injectable HTTP override so offline Pester tests can fabricate 429-once-then-success
  and persistent-429 → assert retry counts without sleeps or a live server.

## Snipe-IT API specifics
- Base `https://<host>/api/v1`; auth `Authorization: Bearer <PAT>`.
- Exact user match by Employee No: `GET /api/v1/users?employee_num=<urlencoded>&limit=5` →
  `{ "total": N, "rows": [ { id, username, email, assets_count } ] }`.
- `DELETE /api/v1/users/:id` is a SOFT delete (Laravel SoftDeletes): restorable via
  `POST /users/:id/restore`. No permanent purge through the API.
- Users with checked-out assets (`assets_count > 0`) refuse deletion — surface as `blocked_assets`
  rather than attempt.

## Secret handling when the user pastes a live token
Users will paste a real API token directly into chat / shell / terminal. Never store it in memory,
files, or repo. Advise rotating/reissuing the PAT after confirming the tool works, and prefer
`$env:VAR`/dedicated low-perm token over inline/hardcoded. Keep `Protect-X` redaction (token +
`Bearer ...` masked) on every error-render path.

## Env-var-driven credentials/URL params (stop retyping every run)
Users tire of passing `-BaseUrl`/`-AuthToken` on every invocation and will ask to make them
"variables". The proven shape (keeps -CsvPath mandatory, everything else untouched):
- Drop `[Parameter(Mandatory)]` on the two, keep `[ValidateNotNullOrEmpty()]`, and give defaults:
  `[string]$BaseUrl = $env:SNIPEIT_BASE_URL`, `[string]$AuthToken = $env:SNIPEIT_TOKEN`.
- At the start of the main path, validate: if `IsNullOrWhiteSpace($BaseUrl)` throw a guard that
  NAMES the env var (e.g. "Pass -BaseUrl or set SNIPEIT_BASE_URL.") — same for token. Never print
  the token's value in the guard/default/help.
- EXECUTION PRECEDENCE is automatic in PowerShell: an explicit `-Xxxx value` assigns the param,
  overriding the `= $env:...` default, so explicit-beats-env comes for free. Test it anyway.
- Doc the pattern in the header `.EXAMPLE` so future renders are self-documenting.
Why it matters: rotation becomes a one-line env change, the token stays out of shell history, and
the bare `pwsh -File tool.ps1 -CsvPath file.csv` run still works offline (env vars resolve in tests
via BeforeAll/AfterAll set/clear).

## Preferred review gate: Codex builds, then Claude CLI reviews (user preference)
This user explicitly asks, for deliverable script work, to **"use codex then use claude to check
if it is right"** — i.e. Claude as an INDEPENDENT second-model reviewer AFTER a Codex build and
BEFORE landing/pushing. Honor that ordering:
1. Codex (via leaf subagent) implements the spec; you independently re-run the Pester/verify gate.
2. Then hand the resulting files + the `git diff` + the spec to the Claude Code CLI as a strict,
   read-only reviewer (`claude -p '<review prompt>'`, NO file edits), requiring an explicit
   verdict (APPROVE / APPROVE-WITH-NOTES / REJECT) with per-finding severity/file/issue/fix.
   Judge correctness + safety from the code only; never let it rubber-stamp the build agent's claim.
3. Gate any push on the independent verdict (and on your own re-run), not on the builder's "green".
See `independent-second-model-review` for the general pattern; the Codex→Claude CLI invocation
detail lives in `references/coding-agent-cli-invocations.md`.

## Docker container validation environment (when host has no pwsh)

When the Hermes host has Docker (socket at `/var/run/docker.sock`) but no `pwsh` binary installed, run all PowerShell validation inside a throwaway container instead of installing pwsh on the host:

```bash
# Pull once (stays cached)
docker pull -q mcr.microsoft.com/powershell:7.4-ubuntu-22.04

# Install modules for the session, run gates
docker run --rm -v "/host/script/path":/work -w /work \
  mcr.microsoft.com/powershell:7.4-ubuntu-22.04 \
  pwsh -NoProfile -c '
    Set-PSRepository PSGallery -InstallationPolicy Trusted
    Install-Module Pester -Scope CurrentUser -Force
    Import-Module Pester
    Invoke-Pester -CI
    [System.Management.Automation.Language.Parser]::ParseFile("/work/script.ps1")
  '
```

**Key gotchas:**
- Container runs as root; files written to a mounted volume are owned by root. Run with `--user $(id -u):$(id -g)` when the container user has write permission, or `chown` output files after the container exits.
- `Install-Module -Scope CurrentUser` is required inside the container (no sudo). The root user's `CurrentUser` is `/root/.local/share/powershell/Modules/` — modules are ephemeral per-container unless you set `$env:PSModulePath` to a mounted path.
- Pester 6.2.0 and PSWritePDF 0.0.20 are known-good versions on the `7.4-ubuntu-22.04` image. Pin via `Install-Module -RequiredVersion 6.2.0 -Scope CurrentUser -Force` when version stability matters.

### PSWritePDF API probe (always verify before building PDF gates)

PSWritePDF's command syntax changed between 0.1.x (old `New-PDFDocument` / `Add-PDFText`) and 0.0.x (scriptblock-based `New-PDF`). Verify the installed version's API before writing PDF-generation code:

```powershell
$f = "/tmp/probe.pdf"
New-PDF -FilePath $f { New-PDFText -Text "verify" }
$h = [System.IO.File]::ReadAllBytes($f)[0..3]
[System.Text.Encoding]::ASCII.GetString($h)   # must return "%PDF"
```

Confirmed working on PSWritePDF 0.0.20. Always probe rather than assuming which API namespace the installed version uses.