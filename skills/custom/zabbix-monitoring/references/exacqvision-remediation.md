# exacqVisionServer — Auto-Remediation Example

Complete working example of the auto-remediation pattern for the exacqVisionServer
service on Windows Server 2016 (10.1.0.208). Zabbix server at 10.1.2.61.

## Architecture

```
Camera Server (10.1.0.208, WS2016)
  │
  ├─ service.info[exacqVisionServer,state] ──── Zabbix polls every 60s
  │
  ├─ If STOPPED for 5 min ──────→ Trigger: "exacqVisionServer DOWN" (HIGH)
  │                                Action: Remote command runs script
  │                                  │
  │                                  ├─ Try 1 (20s) → SUCCESS? auto-resolve
  │                                  ├─ Try 2 (20s) → SUCCESS? auto-resolve
  │                                  └─ Try 3 (20s) → FAILED? status=FAILED
  │                                                      ↓
  └─ exacq.restart.status=FAILED ──→ Trigger: "Restart FAILED" (DISASTER)
                                       Action: Email ldecareaux@nomma.net
```

## Timeline (Production)

| Phase | Duration | Cumulative |
|-------|----------|------------|
| Zabbix detects STOPPED | ~1 min (60s poll) | 1 min |
| Zabbix trigger fires (5-min debounce) | 5 min | 5 min |
| Action runs script → retry 1 | ~10s | ~5 min 10s |
| Gap | 20s | ~5 min 30s |
| Retry 2 (if needed) | ~10s | ~5 min 40s |
| Gap | 20s | ~6 min |
| Retry 3 (if needed) | ~10s | ~6 min 10s |
| **Total (worst case)** | | **~6 min** |

## Template Triggers

| Trigger | Expression | Severity | Manual close |
|---------|-----------|----------|-------------|
| service DOWN | `min(service.info[exacqVisionServer,state],5m)=6` | HIGH | No |
| restart FAILED | `last(exacq.restart.status)="FAILED"` | DISASTER | Yes |

## Status Flag

| File | Content |
|------|---------|
| `C:\ProgramData\Zabbix\exacqvision\exacq_restart_status.txt` | RUNNING / WAITING / RESTARTED / FAILED / NOT_FOUND |

## Files

The monitoring pack lives in the [NOMMA-ZABBIX](https://github.com/l0cky12/NOMMA-ZABBIX) repo:

- `ExacqVision/scripts/exacq_restart.ps1` — 134-line PowerShell script, goes straight to retries (no debounce), 3 retries with 20s gaps, log rotation
- `ExacqVision/agent/userparameter_exacq.conf` — 3 UserParameters (status, detail, uptime)
- `ExacqVision/templates/template_exacqvision.yaml` — Zabbix 7.x template with 3 items, 2 triggers, 1 value map
- `ExacqVision/docs/deployment.md` — 8-step deployment guide with exact Zabbix Action configs

## Script Evolution

### v1 — Initial release (3b8852d)
- Hardcoded 10-minute debounce (`Start-Sleep -Seconds 600`)
- Em dashes (`—`) in strings
- `$i:` in double-quoted strings (PS5.1 PSDrive parsing issue)

### v2 — `-Fast` switch added (97ecdc5)
- `[switch]$Fast` parameter: 120s debounce with `-Fast`, 600s without
- Dynamic log message using the debounce variable

### v3 — PS5.1 compatibility fix (6bd9e47)
- Changed all `$i:` to `${i}:` in double-quoted strings (fixes `InvalidVariableReferenceWithDrive`)
- Replaced em dashes with ASCII hyphens (fixes code-page corruption on copy to Windows)

### v4 — Remove double-debounce, calibrate timings (1fe94c1)
- **Removed internal script debounce entirely** — the Zabbix trigger already debounces (5-min `min()` window), so the script no longer waits before retrying
- **Removed `-Fast` switch** — no longer needed without a debounce to shorten
- **Zabbix trigger: 10m → 5m** — cuts blind time in half for critical school-wide services
- **Retry gap: 30s → 20s** — faster recovery between attempts
- All docs updated to match

### v5 — Template import fixes (a575004, 7ebd564)
- **Added missing `uuid` to template_group** — Zabbix 7.2 YAML export requires every template group to have a `uuid` field. Omitting it produces: `Invalid tag "...": the tag "uuid" is missing`.
- **Fixed `value_type: CHARACTER` → `CHAR`** — Zabbix 7.2 YAML format uses `CHAR` (not `CHARACTER`) for character-type items. Using `CHARACTER` produces: `unexpected constant "CHARACTER"`.
- **Reverted numeric `value_type` back to string names** — After mistakenly changing `value_type` to numeric values (0/1/3), got: `a character string is expected`. The YAML format requires string names (`UNSIGNED`, `CHAR`, `FLOAT`), not integers. The JSON format (PaperCut template) accepts quoted strings, but YAML uses unquoted string names.

### v6 — Zabbix 7.4 template compatibility (0230f84)
- **Bumped version from `"7.2"` to `"7.4"`** — The template version must match the target Zabbix server version.
- **Valuemap mapping `value` as string, not integer** — All `value: 0` to `value: 255` become `value: "0"` to `value: "255"`. Zabbix 7.4 strict parser rejects integer values with `a character string is expected`. Fixes the primary import error.
- **Added `valuemap` reference to service state item** — The valuemap `exacq_service_state` was defined but never referenced by any item. Added `valuemap: name: "exacq_service_state"` to the service state item so human-readable labels appear in the Zabbix frontend.
- **Fixed `recovery_mode: EXPRESSION` → `NONE`** — `EXPRESSION` is a Zabbix 6.x legacy constant. Valid values in 7.4 are `NONE`, `RECOVERY_EXPRESSION`, or `OK`. Both triggers (DOWN and FAILED) updated. DOWN trigger auto-resolves via expression returning false; FAILED trigger uses `manual_close: YES` so admin closes it in the UI.

### v7 — UUIDv4 format enforcement (6a31554, 96afe12)
- **Removed UUID dashes** — Zabbix 7.4 requires 32-character hex UUIDs (no dashes). All 8 UUIDs stripped of `-`. `must be 32 characters long`.
- **Converted to proper UUIDv4** — Zabbix 7.4 validates the UUID version nibble (13th hex digit = `4`) and variant nibble (17th hex digit = `8`/`9`/`a`/`b`). Previous UUIDs were uuid5-based (v5, 13th digit != `4`). Rejected with `UUIDv4 is expected.`
- **Used Python `uuid.uuid4().hex`** to generate valid v4 UUIDs without dashes.
- **Lesson: Zabbix imports errors are progressive** — fix one UUID issue (dashes), the next surfaces (v4 format). Start with template group UUID, then template, items, triggers, valuemaps — each appears one at a time in the import error.

## Key Design Decisions

1. **Single debounce, not double** — The Zabbix trigger's `min(5m)=6` is the only debounce. The script does NOT add another wait layer. This avoids the common mistake of stacking two delays (trigger + script) that doubles downtime.
2. **5-minute trigger window** — calibrated for critical services (school cameras, doors, etc.). Adjust per service: 10m for non-critical, 2m for high-availability.
3. **Script called by Action, not polled** — the restart script runs only when the DOWN trigger fires, not every 60s.
4. **Separate FAILED trigger** — auto-resolve works naturally: if the restart succeeds, the DOWN trigger resolves and FAILED never fires.
5. **Manual close on FAILED** — admin must explicitly acknowledge the failure.
6. **Log rotation at 1 MB** — avoids filling `C:\ProgramData`.

## Testing

Since the script has no internal debounce, testing is straightforward:

```powershell
# 1. Stop the service
Stop-Service exacqVisionServer -Force

# 2. Run the script directly
& "C:\Program Files\Zabbix Agent 2\scripts\exacq_restart.ps1"

# 3. Watch the log
Get-Content "C:\ProgramData\Zabbix\exacqvision\exacq_restart.log" -Wait

# 4. After ~90s (3 retries × 20s gaps + 10s start time), check result
Get-Content "C:\ProgramData\Zabbix\exacqvision\exacq_restart_status.txt"
# Expected: RESTARTED

# 5. Verify the service came back
Get-Service exacqVisionServer
```

### Full end-to-end test (trigger + script)

To test the complete Zabbix automation chain (not just the script):

1. Stop the service
2. Wait 5 minutes for the Zabbix trigger to fire
3. The Zabbix Action runs the remote command automatically
4. Check the log and status file for the result
5. Verify the service is back

## PowerShell Version Compatibility

This script was tested on Windows Server 2016 (PowerShell 5.1). Key lessons for PS5.1 compatibility:

- **`$i:` in strings → use `${i}:`** — PS5.1 parses `$i:SUCCESS` as a PSDrive-qualified variable reference and throws `InvalidVariableReferenceWithDrive`. Always use `${i}:` when a colon immediately follows a variable in a double-quoted string.
- **ASCII only** — Non-ASCII characters (em dashes, smart quotes) corrupt when the script is copied to a Windows server via console copy-paste or PSRemoting due to code-page mismatch. Use plain ASCII hyphens and quotes.
- **Test on the actual target** — PS5.1 behavior differs from PS7 in subtle ways. Always run the script on the target OS version before assuming it works.