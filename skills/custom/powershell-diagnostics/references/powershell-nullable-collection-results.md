# Nullable Collection Results: Session Reference

## Failure mode

Under `Set-StrictMode -Version Latest`, a later expression such as `$helpdeskDirect.Items` or `$teacherAuMembers.Items` can terminate the script when a collection read was never attempted, returned `$null`, or returned a failed result. Checking only `$null` is insufficient because a non-null failed result may still have `Succeeded = $false` or lack `Items`.

## Durable repair pattern

Introduce two helpers:

- `Get-CollectionItems`: returns `@()` for a null result, missing `Items`, or null `Items`; otherwise returns the items as an array.
- `Test-CollectionSucceeded`: returns true only when a real Boolean `Succeeded` property exists and is true.

Use the success helper for status decisions and the items helper for enumeration. Keep the failed result's error text in `UNKNOWN` output.

## Coverage checklist

Audit every collection result, not only the variables named in the bug report:

- direct/transitive group members and owners;
- Administrative Unit members;
- directory roles and schedule instances;
- role definitions, assignments, and PIM requests;
- role-assignable group inventory and nested reads;
- audit event collections.

Also check optional empty-string IDs passed into mandatory function parameters. `[AllowEmptyString()]` is an appropriate fix when the function intentionally accepts an omitted ID and performs a display-name fallback.

## Deterministic degraded-read validation

Stub module import, Graph connection, and context functions. Make the Graph read wrapper throw a predictable exception. Run the complete script against a temporary output root and assert:

1. the process completes;
2. `summary.json` exists;
3. output includes `UNKNOWN` checks and captured errors; and
4. no tenant write function is invoked.

## Static validation

Run PowerShell parser validation through `[System.Management.Automation.Language.Parser]::ParseFile`. Scan the full script for:

- forbidden Graph write cmdlets matching `New-/Set-/Update-/Remove-/Add-Mg*`;
- `Invoke-MgGraphRequest` methods other than `GET`; and
- direct nullable-result `.Items` dereferences.

Parser validation alone is not enough: the degraded-read harness exercises the strict-mode runtime path.
