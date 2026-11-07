---
name: powershell-diagnostics
description: "Use when hardening PowerShell diagnostics for API reads."
version: 1.0.0
author: Hermes (orchestrator)
license: MIT
metadata:
  hermes:
    tags: [powershell, diagnostics, strict-mode, api, read-only, validation]
    related_skills: [systematic-debugging, action1-powershell]
---

# Read-Only PowerShell Diagnostics

## Overview

Harden PowerShell diagnostic scripts that collect API or Microsoft Graph state while preserving the distinction between confirmed `TRUE`/`FALSE` and unavailable `UNKNOWN`. These scripts commonly combine strict mode, delegated API reads, pagination, and JSON artifact generation; a single failed collection read must not terminate later reporting.

## When to Use

Use when a PowerShell diagnostic or inventory script:

- runs under `Set-StrictMode -Version Latest`;
- consumes Graph/API collection results such as members, owners, roles, assignments, requests, or audit events;
- must remain read-only; or
- needs parser, safety, and degraded-read validation before delivery.

Also use for **Windows endpoint diagnostics** that investigate common support issues — "blocked by admin" errors, app launch failures, permission denials — where multiple mechanisms (AppLocker, UAC, Smart App Control, Defender ASR, Code Integrity) can produce similar symptoms and must be systematically differentiated.

## Core Workflow

1. **Read the complete artifact and map result flow.** Identify every API/read wrapper, result shape, and downstream consumer. Search specifically for direct `.Items`, `.Succeeded`, and `.Error` dereferences.
2. **Identify the failure contract.** A failed read may be `$null`, may omit a property, or may return a result with `Succeeded = $false`. Do not assume a wrapper always returns its nominal object.
3. **Add normalization helpers at the boundary.** Use a helper that returns `@()` for null/missing/null `Items`, and a helper that returns true only for an actual Boolean `Succeeded` property whose value is true.
4. **Route every collection consumer through normalization.** Cover direct/transitive membership, owners, Administrative Unit members, directory roles, role definitions, role assignments, PIM instances, schedule requests, role-assignable groups, and audit events. Do not fix only the first reported variable.
5. **Preserve semantic status.** If a read failed, emit `UNKNOWN` with the captured error where possible. Never turn an unavailable read into `FALSE`, and do not silently report a successful empty collection.
6. **Keep optional identity parameters safe.** If an optional string ID defaults to an empty string and is passed to a mandatory function parameter, allow empty strings explicitly or avoid mandatory binding for that parameter.
7. **Preserve read-only scope.** Do not add write cmdlets, mutation endpoints, or non-GET methods while repairing resilience.
8. **Validate with a degraded-read harness.** Stub module/connection setup, make the API read function fail deterministically, run the full script, and assert that JSON artifacts are still created with `UNKNOWN` statuses and captured errors.
9. **Run static safety scans.** Parse with PowerShell's language parser; scan for forbidden `New-/Set-/Update-/Remove-/Add-Mg*` write cmdlets, non-GET `Invoke-MgGraphRequest` methods, and direct nullable collection `.Items` dereferences.
10. **Report exact evidence.** Include the artifact path, parser result, static scan counts, degraded-read execution result, and any live-tenant verification limitations.
11. **Treat later parser errors as possible cascades.** When PowerShell reports a missing parenthesis, incomplete hashtable, or error near a later artifact/output block, inspect earlier method calls and nested expressions first. Repair the earliest syntax fault, then rerun the parser from the top before changing downstream code.
12. **Simplify nested method arguments during repair.** If a static method call contains a command invocation as an argument, such as `[string]::IsNullOrWhiteSpace((Get-StringProperty ...))`, assign the command result to a clearly named temporary variable and pass that variable to the method. This reduces parser ambiguity and makes strict-mode/null behavior easier to test.
13. **Honor direct-output requests for prompts.** When the user asks for a prompt or script in chat, provide one complete copy-pasteable code block rather than a summary, attachment, or multi-step description. The prompt must require editing the real artifact and returning evidence, not merely suggesting a fix.

See `references/powershell-parser-cascade-and-repair.md` for the nested-expression reproduction, safe rewrite pattern, and whole-file validation checklist.

## Recommended Helper Pattern

```powershell
function Get-CollectionItems {
    param([Parameter(Mandatory = $false)]$CollectionResult)
    if ($null -eq $CollectionResult) { return @() }
    $itemsProperty = $CollectionResult.PSObject.Properties['Items']
    if ($null -eq $itemsProperty -or $null -eq $itemsProperty.Value) { return @() }
    return @($itemsProperty.Value)
}

function Test-CollectionSucceeded {
    param([Parameter(Mandatory = $false)]$CollectionResult)
    if ($null -eq $CollectionResult) { return $false }
    $succeededProperty = $CollectionResult.PSObject.Properties['Succeeded']
    return ($null -ne $succeededProperty -and
        $succeededProperty.Value -is [bool] -and
        $succeededProperty.Value)
}
```

Use `Test-CollectionSucceeded` before producing success evidence, then consume items only through `Get-CollectionItems`.

## Resilient Multi-Step Diagnostic Pattern

For scripts that run many independent checks (system state, services, connectivity, event logs, certificates) where a single check failure must not abort the whole suite:

```powershell
# Report collector — use this instead of Write-Host scattering.
$Report = [System.Collections.Generic.List[string]]::new()

function Add-Section($Title) {
    $Report.Add('')
    $Report.Add('=' * 70)
    $Report.Add($Title)
    $Report.Add('=' * 70)
}

# Wrapper: one failed check records UNKNOWN, never terminates.
function Invoke-Check {
    param([string]$Name, [scriptblock]$Command)
    Add-Section $Name
    try {
        $out = & $Command 2>&1
        if ($null -eq $out -or ($out.Count -eq 0)) {
            $Report.Add('(no output returned)')
        }
        else {
            $out | ForEach-Object { $Report.Add([string]$_) }
        }
    }
    catch {
        $Report.Add('UNKNOWN — read failed:')
        $Report.Add("  $($_.Exception.Message)")
    }
}

# Run checks:
Invoke-Check 'Service status' { Get-Service vmms }
Invoke-Check 'Disk free space' { Get-Volume | Where-Object DriveLetter }

# Write report at end:
$reportDir = if ($PSScriptRoot) { $PSScriptRoot } else { (Get-Location).Path }
$reportPath = Join-Path $reportDir ("Diagnostic_{0:yyyyMMdd_HHmmss}.txt" -f (Get-Date))
$Report | Set-Content -Path $reportPath -Encoding UTF8
$Report | ForEach-Object { Write-Host $_ }
```

Key points:
- `$ErrorActionPreference = 'Continue'` at script scope (not 'Stop' or 'SilentlyContinue') — each `Invoke-Check` handles its own errors, one failing check never kills the script.
- `[System.Collections.Generic.List[string]]` avoids array rebuild overhead but the real purpose is deterministic append without PowerShell's immutable-array reassignment surprises.
- The `$PSScriptRoot` fallback pattern (`$reportDir = if ($PSScriptRoot) { $PSScriptRoot } else { (Get-Location).Path }`) matters because `$PSScriptRoot` is empty when a user pastes the script into a console instead of running it from a `.ps1` file. Without the fallback, `Join-Path` gets an empty string for `-Path` and throws `ParameterArgumentValidationErrorEmptyStringNotAllowed`.

See `references/resilient-diagnostic-patterns.md` for expanded rationale, when to add retry logic, and how to combine with the degraded-read harness.

## Validation Checklist

- [ ] Full script has been read before editing.
- [ ] Parser validation passes with zero errors.
- [ ] Degraded-read harness reaches artifact creation without terminating.
- [ ] Report contains `UNKNOWN` for unavailable checks and retains error records.
- [ ] Direct affected-result `.Items` dereferences are gone.
- [ ] Forbidden Graph write cmdlet scan returns zero matches.
- [ ] Non-GET Graph method scan returns zero matches.
- [ ] Read-only safety fields remain intact.
- [ ] Final response uses the requested schema exactly when one is provided.

## Pitfalls

- Guarding only `$null` is insufficient: a non-null failed result can still have `Succeeded = $false` or no `Items` property.
- Replacing a failed collection with `@()` without carrying failure state falsely implies a successful empty result.
- A static scan that only checks the named variables misses other nullable collection consumers; scan the entire script and inspect all result wrappers.
- Parser-only validation does not exercise strict-mode runtime paths; always run a deterministic unavailable-read harness.
- Do not report live Graph success when validation used mocks; clearly separate static/degraded-read evidence from live-tenant evidence.
- **Bash mangles inline pwsh.** When you verify or generate PowerShell from a bash-driven session (agent, CI, one-shot), do NOT inline a parser/AST call inside a double-quoted `pwsh -Command "..."`. bash expands `$null`, `$tokens`, `$errors`, etc. inside the double quotes, so `[ref]$null` arrives mangled and the check silently doesn't do what you think (e.g. `MethodException: Argument: '2' should be a System.Management.Automation.PSReference`). Write a small temp `.ps1` with `write_file` and run it cleanly:
  `pwsh -NoProfile -File /tmp/parsecheck.ps1`
  A clean AST parse verifier that returns `PARSE OK: 0 syntax errors` and a non-zero exit on any parse error is in `scripts/verify-powershell-parse.ps1`. Use it after any generated/edited `.ps1` before trusting it.

## References

- Session-specific reproduction, helper pattern, and scan commands: `references/powershell-nullable-collection-results.md`
- Windows "blocked by admin" error diagnosis (UAC vs AppLocker differentiation): `references/windows-blocked-by-admin-diagnosis.md`
