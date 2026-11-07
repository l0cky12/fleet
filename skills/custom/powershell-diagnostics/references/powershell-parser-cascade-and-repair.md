# PowerShell parser-cascade and repair reference

## Why the displayed error can be misleading

PowerShell parses the whole syntactic construct before executing it. A malformed nested method-call expression inside an ordered hashtable can cause later lines—such as an artifact array or `Write-Host` block—to be reported as incomplete or unexpected. Treat the earliest parser location as the likely root cause; later errors are often cascades.

## Reproduction pattern

This style is easy to make ambiguous or malformed during generated-script assembly:

```powershell
OnPremisesImmutableIdPresent = -not [string]::IsNullOrWhiteSpace(
    Get-StringProperty $targetUser 'onPremisesImmutableId'
)
```

The safer repair is to separate the command invocation from the static method call:

```powershell
$onPremisesImmutableId = Get-StringProperty `
    -Object $targetUser `
    -Name 'onPremisesImmutableId'

$targetReport = [ordered]@{
    OnPremisesImmutableIdPresent = -not [string]::IsNullOrWhiteSpace(
        $onPremisesImmutableId
    )
}
```

An even more compact form is acceptable when it parses clearly:

```powershell
$onPremisesImmutableId = Get-StringProperty -Object $targetUser -Name 'onPremisesImmutableId'
$targetReport = [ordered]@{
    OnPremisesImmutableIdPresent = -not [string]::IsNullOrWhiteSpace($onPremisesImmutableId)
}
```

## Whole-file repair procedure

1. Read the entire script before editing.
2. Run the PowerShell language parser and record every error in line order.
3. Fix the earliest syntax error first; do not chase downstream artifact/output errors until the parser is clean.
4. Rerun the parser after each structural repair.
5. Search all nested static-method calls, multiline command invocations, ordered hashtables, and array expressions for the same construction pattern.
6. Under `Set-StrictMode -Version Latest`, inspect every optional property and every result-wrapper dereference.
7. Normalize collection results before consuming them; distinguish failed/unknown reads from successful empty collections.
8. Run a deterministic degraded-read harness with null, missing-property, failed-read, empty, and paginated responses.
9. Validate JSON artifacts by reading each generated file back through a JSON parser.
10. Run static safety scans for Graph write cmdlets and non-GET request methods.

## Evidence to require from a repair specialist

- Absolute path of the modified script.
- `PARSER_OK` with zero parser errors.
- Counts for forbidden Graph write cmdlets and non-GET methods.
- Result of nullable-result dereference review.
- Degraded-read test showing the script continues and emits `UNKNOWN` with retained errors.
- JSON read-back validation for every expected artifact.
- Explicit statement that no live-tenant validation was claimed unless it actually occurred.
