# Zabbix Agent 2 Config Repair: Corrupted Include Directive

When a deployment script's Include-edit logic goes wrong, the agent fails to start with a config parse error at a specific line. The error message gives the line number but not always the cause. This reference covers the diagnostic → repair workflow.

## Symptom

```
[FAIL] Restart failed: Service 'Zabbix Agent 2' cannot be started.
[FAIL] Self-test: zabbix_agent2 -t <key>
       zabbix_agent2: ERROR: Cannot read configuration: cannot parse configuration at line 558: missing assignment operator.
```

## Root-cause candidates

The line number points to the Include directive. The most common causes:

| Cause | What happened |
|-------|---------------|
| **Truncated Include** | Script cut the line mid-value — `Include=.\zabbix_agent2.d\` with no `*.conf` (can't tell if it's a path or a partial). |
| **Double Include** | Script removed old Include lines, appended its own, but missed one — now two Include lines, one of which is a leftover from the host's previous config. |
| **Stray characters from remove-dance** | Script did `Remove-Item` + `Add-Content` on the same line or mis-calculated offset, leaving `Includezabbix_agent2.d\*.conf` or similar. |
| **Windows line-ending corruption** | CRLF vs LF mismatch rare but can cause `=` to be absorbed into a preceding carriage return, producing `Include\r` as the key name. |

## Step 1 — Show the offending context

```powershell
$conf = 'C:\Program Files\Zabbix Agent 2\zabbix_agent2.conf'
$lines = Get-Content $conf
"Context around line 558:"
$start = [Math]::Max(0, 553); $end = [Math]::Min($lines.Count - 1, 562)
for ($i = $start; $i -le $end; $i++) { "{0,5}: {1}" -f ($i + 1), $lines[$i] }

""
"All Include lines in file:"
for ($i = 0; $i -lt $lines.Count; $i++) {
    if ($lines[$i] -match 'Include') { "{0,5}: {1}" -f ($i + 1), $lines[$i] }
}
```

This shows the exact content at the failing line and every `Include=` in the file.

## Step 2 — Check for a backup from the deployment script

Most deployment scripts that modify `zabbix_agent2.conf` create a timestamped backup:

```powershell
Get-ChildItem "$env:ProgramFiles\Zabbix Agent 2\zabbix_agent2.conf.bak*" | Sort-Object LastWriteTime -Descending | Select-Object -First 3
```

If a clean backup exists (from *before* the Include edit), the nuclear option is:
- Restore the backup, append one clean `Include=.\zabbix_agent2.d\*.conf` on a new line, self-test, restart.

## Step 3 — Repair

Strip all current Include lines and add exactly one correct relative one:

```powershell
$conf = 'C:\Program Files\Zabbix Agent 2\zabbix_agent2.conf'
$lines = [System.Collections.Generic.List[string]](Get-Content $conf)

$removed = @()
for ($i = $lines.Count - 1; $i -ge 0; $i--) {
    if ($lines[$i] -match '^\s*Include\s*=') {
        $removed += "line $($i + 1): $($lines[$i])"
        $lines.RemoveAt($i)
    }
}

# Append clean Include (always relative to avoid path bugs)
$lines.Add('Include=.\zabbix_agent2.d\*.conf')

# Backup before write
Copy-Item $conf "$conf.bak-repair-$(Get-Date -Format yyyyMMdd-HHmmss)" -Force

Set-Content -Path $conf -Value $lines -Encoding ASCII

"Removed $($removed.Count) malformed Include line(s):"
$removed | ForEach-Object { "  $_" }
"Appended: Include=.\zabbix_agent2.d\*.conf"
```

## Step 4 — Self-test before restart

```powershell
$exe = 'C:\Program Files\Zabbix Agent 2\zabbix_agent2.exe'
$output = & $exe -c $conf -t "agent.ping" 2>&1 | Out-String
$output.Trim()
if ($LASTEXITCODE -ne 0) {
    "SELF-TEST FAILED — do not restart. Inspect the dump above."
    exit 1
}
"Self-test passed. Safe to restart."
```

Use `agent.ping` (built-in, needs no UserParameter or script) rather than a custom key — if that passes, the config parses cleanly and the agent will start.

## Step 5 — Restart and verify

```powershell
Restart-Service "Zabbix Agent 2"
Start-Sleep 3
$svc = Get-Service "Zabbix Agent 2"
"Service: $($svc.Name) — $($svc.Status)"
if ($svc.Status -eq 'Running') {
    # Verify the custom key now works too
    $result = & $exe -c $conf -t "tls.certs.win.discovery" 2>&1 | Out-String
    $result.Trim()
}
```

## Prevention: Hardened deployment script pattern

When writing a script that modifies the Include directive on Windows, use this flow instead of a naive remove-and-append:

1. **Collect** all existing Include lines — count them, print their content.
2. **Validate** each one: does it match `^Include=.\zabbix_agent2.d\*.conf$` exactly?
3. **Only modify if needed** — if the correct relative Include already exists and no broken ones exist, skip any changes.
4. **Backup** with timestamp before any write.
5. **Atomic write** — write to a temp file, then rename over the original.
6. **Self-test** before reporting success. If self-test fails, restore the backup and report the issue.
7. **Never restart without a passing self-test.**

## Error adjunct: what "missing assignment operator" actually means

Zabbix's config parser uses a simple `key = value` grammar. When it hits `cannot parse configuration at line N: missing assignment operator`, it means:

- The line has content that looks like it *should* be a key=value, but there's no `=` separating them — or the `=` was absorbed into another token
- For Include specifically: `Include=.\.\zabbix_agent2.d\*.conf` (escaped-dot doubled) or `Include C:\...` (space instead of `=`) both produce this error
- The "line 558" gives you the *first* unparseable line; the file may have other errors past that point that won't surface until line 558 is fixed

## Cross-reference

- `references/zabbix-agent-include-directive.md` — why absolute paths on Windows fail
- `action1-powershell` skill: `Ensure-IncludeDirective` function pattern
- Error message references: `action1-powershell` skill's pitfalls
