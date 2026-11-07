# Windows SSL Certificate Monitoring Deployment

Deployment of SSL cert monitoring to Windows Zabbix Agent 2 hosts. The working implementation lives at `~/Projects/NOMMA-ZABBIX/SSL-Certificates/` (commit a2c3a7d on main).

## Script Structure

The deployment script (`Setup-ZabbixSslMonitoring.ps1`) follows the transactional candidate-first pattern (see `infrastructure-deployment-readiness` skill's Key Techniques section):

| Step | What it does |
|------|-------------|
| 0. Preflight | Verify agent dir exists, agent exe exists, service exists. Create temp dir for downloads, backup dir, script dir, `zabbix_agent2.d` dir. |
| 1. Download + verify | Fetch pinned-commit files from repo into temp. SHA-256 verify each against a known-good hash baked into the script. Rejects tampered or wrong-branch files BEFORE touching anything live. |
| 2. Build candidate | Read `zabbix_agent2.conf`, repair any legacy debris from broken deploys (orphan timestamps, broken Include lines), strip the old managed block, append new managed block with correct Include. Write to a temp candidate file. Validates candidate with `-T` BEFORE installing. |
| 3. Backup + install | Backup each existing file (`confPath`, `scriptPath`, `sslConfPath`) to the backup dir. Track files that didn't exist (these become `$newFiles` — deleted on rollback). Write all three target files. Atomic move of candidate over live config. |
| 4. Re-validate live | `zabbix_agent2.exe -c <conf> -T` against the live paths. If this fails, the backup install state is wrong — abort. |
| 5. Restart | Restart-Service (or Start-Service if it was stopped), wait up to 60s for Running. |
| 6. Functional test | Run `-t tls.certs.win.discovery`. Parse JSON output (strip `<key> [s|` prefix before parsing). Requires >=1 cert or warns if store legitimately empty. Test expiry with a discovered thumbprint. Non-numeric or ZBX_NOTSUPPORTED throws (full rollback). |
| Catch block | Run Restore-All (restore each backup independently + delete new files), then Ensure-AgentRunning (start if it was running before, verify). |

## Key Patterns Specific to Windows

### Bounded Marker Block

Use `# BEGIN Setup-ZabbixSslMonitoring.ps1 (managed block - do not edit)` / `# END Setup-ZabbixSslMonitoring.ps1` markers in `zabbix_agent2.conf`. The script validates that exactly zero or one well-formed block exists before filtering. Mismatched or duplicate blocks ABORT — they require manual fix.

The block contains only the Include line for `zabbix_agent2.d\*.conf`. Nothing else goes between the markers.

### Legacy Debris Repair (Built into Candidate Build)

Instead of a separate preflight step that rejects the broken config, repair happens during candidate generation. Specific line patterns removed:

- `# Added by Deploy-ZabbixSslMonitoring.ps1 on ` — orphan marker from a prior broken deployment
- `YYYY-MM-DD HH:MM:SS` on its own line — orphan timestamp from prior broken deployment
- `Include=.\zabbix_agent2.d\*.conf` (commented or uncommented) — template example that blocks agent start on Windows
- `Include=c:\zabbix\zabbix_agent2.userparams.conf` — template example, not a real path
- `Include=c:\zabbix\zabbix_agent2.conf.d\...` — template example, not a real path

User-authored Include lines (with different paths) are preserved.

### JSON Output Parsing for `zabbix_agent2 -t`

`zabbix_agent2 -t <key>` outputs `key [s|<value>]`. Before parsing as JSON, strip the prefix up to and including `|`:

```powershell
$full = (& $exe -c $conf -t tls.certs.win.discovery 2>&1 | Out-String)
$jsonPart = ($full -split '\|', 2)[1]
$certs = $jsonPart | ConvertFrom-Json
```

The exit code alone is NOT reliable — `ZBX_NOTSUPPORTED` can print with exit 0. Check for `ZBX_NOTSUPPORTED` in the raw output first, then parse JSON.

### MSI Path

Agent install path is `C:\Program Files\Zabbix Agent 2`. The `windows-ssl.conf` hardcodes `C:\Program Files\Zabbix Agent 2\scripts\...` in its UserParameter definitions, so the deployment script refuses to run if `-AgentDir` is changed to a non-default path.

### ANSI Config Handling

Legacy Windows servers may have `zabbix_agent2.conf` in Windows-1252 (ANSI) encoding. The deployment script reads with strict UTF-8 + `throwOnInvalidBytes=$true`, catches `DecoderFallbackException`, and re-reads with `[System.Text.Encoding]::Default` plus a warning. It always writes back as UTF-8 no BOM.

## Verification Loop Shape

After restart, the script tests TWO keys:

1. `tls.certs.win.discovery` — parse JSON, require >=1 cert or warning for empty store
2. `tls.certs.win.expiry[<thumbprint>]` — using the first discovered cert's thumbprint. Require a numeric return (may be negative for already-expired certs)

Either test failing `ZBX_NOTSUPPORTED` or unparseable output triggers a full rollback.

## Cross-Reference

- `infrastructure-deployment-readiness` skill: **Transactional Config Deployment (Candidate-First)** technique for the general pattern
- `references/zabbix-agent-include-directive.md` — why absolute Include paths fail on Windows
- `references/zabbix-agent-include-repair.md` — post-failure repair when no backup exists
- `~/Projects/NOMMA-ZABBIX/SSL-Certificates/` — the working repo implementation
- SSL section in the parent SKILL.md — endpoint + store-scan design and `{$TLS.ENDPOINTS}` macro convention
