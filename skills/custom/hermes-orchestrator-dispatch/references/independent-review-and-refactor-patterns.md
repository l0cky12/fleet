# Independent cross-model review + PowerShell script refactor patterns

Validated on a Google Workspace Education-Plus license-removal PowerShell tool
(NOMMA-SCRIPTS, build via Codex; review via Claude Opus). Complements §3c/§6.

## 1. Independent review by a DIFFERENT model (Claude Code headless)

When the user wants confirmation that code is right, have a model OTHER than the
implementer review it. Here the code was built by Codex, so Claude Opus reviewed it.

```bash
export HOME=/home/liam            # sandboxed HOME breaks claude credential lookup
cd <repo>
claude -p --model claude-opus-4-8 --output-format text --permission-mode bypassPermissions "<read-only review prompt>"
```

- `--model` takes an alias (`opus`, `sonnet`) or full slug. The CLI itself sometimes
  reports the current default is unavailable and tells you which opus to use (e.g.
  "Claude Fable 5 is currently unavailable. Please use Opus 4.8."). Read that hint.
- The prompt MUST forbid: editing/creating files, running the code, and (for Google)
  contacting live APIs. This is a pure read-only pass. Confirm afterwards with
  `git status --short <dir>/` (must be empty = no files touched).
- Ask for a structured verdict: PASS/PARTIAL/FAIL per area (correctness, safety,
  test adequacy, report schema, defects) plus `OVERALL: PASS | PASS WITH CAVEATS | FAIL`
  and a short defects list. Explicitly say "do not rubber-stamp."
- **Anti-rubber-stamp + anti-Naive-relay:** a "PASS WITH CAVEATS" is NOT a clean pass.
  Independently fact-check each caveat before telling the user it's fine (web-search
  the API doc / community code). This session: Opus flagged `customerId='my_customer'`;
  checking showed Directory accepts `my_customer` but the Licensing API needs the real
  customer id / primary domain — the caveat was real and needed a pre-run fix.
- Capture the verbatim verdict (the key deliverable) via the subagent, quoting it back.

## 2. Google Workspace: Licensing API customerId ≠ Directory `my_customer`

- Directory API `users.list` `customer` param accepts the `my_customer` alias. Fine.
- The **License Manager API** (`licenseAssignments.listForProduct` / `.delete`) path's
  `customerId` generally does NOT accept bare `my_customer`. Working community code
  resolves the real id first (`Customers.get('my_customer').id`) or passes the primary
  domain. Verify against the tenant before any live Licensing call.

## 3. PowerShell parse-check footgun (pwsh 7.6.4)

`$null = [System.Management.Automation.Language.Parser]::ParseFile(...)` with
`[ref]$err` FAILS and THEN spuriously prints PARSE OK if `$err` was never declared:

```
InvalidOperation: [ref] cannot be applied to a variable that does not exist.
```

Pre-declare `$err=$null` first, or the "gate" is fake:

```pwsh
$err=$null
$null=[Parser]::ParseFile('x.ps1',[ref]$null,[ref]$err)
if($err){ $err|%{$_.Message} } else { 'PARSE OK' }
```

## 4. Consolidating a 3-file module tool into one self-contained .ps1

Behavior-identical refactor (did with Codex, verified green):

- Fold every function from the `.psm1` files into the single `.ps1`; drop the
  `Import-Module` lines and `Export-ModuleMember` blocks (functions become script-scope).
- Keep an invoke-guard at the bottom (`if ($MyInvocation.InvocationName -ne '.') {
  ...; exit $exitCode }`) so the script is dot-source testable and doesn't auto-run.
- Rewrite Pester tests to `. $PSScriptRoot/../<script>.ps1` then `Mock` the (now
  script-scope) functions directly — no `InModuleScope`.
- Do NOT delete the now-orphaned `.psm1` files unilaterally; get explicit user approval.
  After deletion, re-run Pester on the committed tree (must stay green).
- Behavior must stay byte-for-byte: params, defaults, scopes, dry-run/apply gate, exit
  codes, secret redaction, lazy assembly load.