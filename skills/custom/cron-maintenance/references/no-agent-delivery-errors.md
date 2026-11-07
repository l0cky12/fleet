# No-Agent Script Delivery Error Patterns

Captured from a live debug session (2026-07-25) where 3 of 3 cron jobs had delivery issues.

## Error: `unknown platform 'webui'`

**Context:** Job was created from a WebUI session. Cron set the origin platform to 'webui', but no_agent script delivery doesn't support WebUI as a target.

**Fix:** `cronjob(action='update', job_id='<id>', deliver='local')` — saves output to `cron/output/<job-id>/` without attempting delivery to any platform.

**Detection:** The job's `last_delivery_error` field shows `"unknown platform 'webui'"` while `last_status` is `ok` (script ran fine, only delivery failed).

## Error: `Matrix send failed: Timeout context manager should be used inside a task`

**Context:** Job was created from a Matrix chat session. The script ran successfully and output was generated, but the cron delivery system couldn't deliver back to the Matrix room (Matrix adapter timed out or session expired).

**Fix:** Same as above — switch to `deliver: 'local'`. Or fix Matrix connectivity first if in-chat delivery is desired.

**Detection:** `last_status` shows `ok` but `last_delivery_error` is non-null with the Matrix error message.

## Error: `Script not found`

**Context:** The cron job's `script` field references a filename (e.g. `obsidian-vault-backup.sh`), but no such file exists at:

```
~/.hermes/profiles/<profile>/scripts/<filename>
```

**Common cause:** Script was created at `~/.hermes/scripts/` (the shared scripts directory) instead of the profile-specific `scripts/` directory. The cron system for a profile only searches its own `scripts/` directory.

**Fix:** Copy the script:
```bash
cp ~/.hermes/scripts/<filename> ~/.hermes/profiles/<profile>/scripts/<filename>
chmod +x ~/.hermes/profiles/<profile>/scripts/<filename>
```

**Detection:** The output log at `cron/output/<job-id>/<timestamp>.md` shows `Script not found: /home/.../scripts/<name>`.

## Job Listing Reference

Use `cronjob(action='list')` to get a table with all key fields. Key fields to inspect when triaging:

| Field | What it tells you |
|-------|------------------|
| `last_status` | `ok` = script ran, `error` = something failed at the cron level, `failed` = script returned non-zero |
| `last_delivery_error` | If non-null, the script ran but delivery failed (common with WebUI/Matrix) |
| `last_run_at` | Stale timestamps mean the job hasn't run recently — check scheduling |
| `script` | If non-empty, it's a no_agent job. Empty means agent-based (LLM-driven) |
| `no_agent` | `true` = script-only, `false` = full agent session |
| `deliver` | `origin` = deliver to the platform it was created on, `local` = save only |
| `schedule` | The cron expression or interval string |

## Rule of Thumb

**no_agent scripts → `deliver: 'local'`.** There's no LLM to compose a nice delivery message, so the raw stdout is captured to a file. Delivery attempts to most platforms (especially WebUI and Matrix when disconnected) will fail or hang.