---
name: zabbix-monitoring
description: Structure and build Zabbix monitoring packs for infrastructure services. Covers repo layout, monitoring pack organization, service-specific port/service discovery, and delegation prompts for orchestrator-based builds.
category: devops
triggers:
  - "Set up Zabbix monitoring for [service]"
  - "Monitor [service] via Zabbix"
  - "Create a Zabbix template for [service]"
  - "Organize a Zabbix monitoring repository"
  - "Build a monitoring pack for [service]"
  - "Add [service] to the Zabbix monitoring repo"
  - "Install Zabbix Agent on Windows"
  - "Deploy Zabbix Agent with PSK"
  - "Windows Zabbix agent [install|deploy|configure]"
  - "Zabbix dashboard not loading|broken|down"
  - "Zabbix Docker [crash|recover|restart|port mapping]"
  - "Zabbix [stack|containers] not [running|reachable]"
  - "Auto-remediate [service]"
  - "Restart [service] when it stops"
  - "Auto-restart [service] via Zabbix"
  - "Remediate [service] if it fails"
---

# Zabbix Monitoring

Build structured, maintainable Zabbix monitoring packs for infrastructure services. Each service gets its own domain folder with a consistent sub-directory layout.

## Repository Layout

Organize a Zabbix monitoring repo by service/domain, not by tool type. The flat layout (`agent/`, `docs/`, `scripts/`, `templates/`) does not scale to multiple services.

### Standard structure

```
<repo-root>/
├── <Service Domain 1>/
│   ├── Scripts/          — PowerShell, Python, Bash health-check helpers
│   ├── Docs/             — Deployment and validation guides
│   ├── Agents/           — Zabbix Agent 2 UserParameter configs (.conf files)
│   └── Templates/        — Zabbix YAML/XML template files
│
├── <Service Domain 2>/
│   ├── Scripts/
│   ├── Docs/
│   ├── Agents/
│   └── Templates/
│
├── README.md             — Map of what's monitored, with links to each domain
├── LICENSE
└── .gitignore
```

### Why this layout

| Aspect | Flat layout | Domain-based layout |
|--------|------------|-------------------|
| Adding a new service | Create 4 new top-level dirs, scatter files | One `mkdir` + sub-folders |
| Finding a file | Guess which tool-level dir it's in | Know which service, find it instantly |
| Template reuse | Generic folder names | Service-specific context |
| CI/CD per service | Hard to scope | Easy to target one domain |

### When to deviate

- If a script or template is **shared across multiple services** (e.g., a common health-check library), put it in a `_shared/` or `Common/` folder at the repo root.
- If a service has **many templates** (10+), break them into sub-folders like `Templates/Minimal/`, `Templates/Full/`.

## Building a Monitoring Pack

### Step 1: Discover the service

Identify what to monitor by asking (or checking):

| Category | What to check |
|----------|--------------|
| **Core services** | What processes/daemons must be running? |
| **Network ports** | What TCP/UDP ports does the service listen on? |
| **Application health** | Does the service have a health API or status endpoint? |
| **System health** | What system resources matter (disk, memory, CPU)? |
| **Business health** | What domain-specific metrics matter? (print jobs, license status, etc.) |

### Step 2: Create the delegation prompt

When delegating to a devops specialist, write a self-contained prompt structured like this:

```
Set up Zabbix monitoring for [service name] on my infrastructure.

Environment:
- [Service] server: [IP/hostname]
- Zabbix server: [Zabbix server IP/hostname]
- [Any service-specific keys, credentials, or config]

What I need monitored (with warning thresholds):

1. Core Services — monitor that these are running and alert if stopped:
   - [Service 1]
   - [Service 2]

2. Port Health — TCP connectivity checks:
   - [Port 1] ([description])
   - [Port 2] ([description])

3. Application Health — via API or log scraping:
   - [App health check 1]
   - [App health check 2]

4. System Health — on the server:
   - Low disk space — warn at <20%, critical at <10%
   - [Other system checks]

5. [Service-specific] — per-printer, per-instance, etc.:
   - [Item 1]
   - [Item 2]

Deliverables:
- Zabbix template XML/YAML with all items, triggers, and discovery rules
- Host configuration steps
- Any scripts needed on the server
- Trigger thresholds set to WARNING first, then CRITICAL

Don't start yet — confirm what info you need and the plan first.
```

### Step 3: Delegate to devops-engineer

Route the prompt to a `devops-engineer` specialist. The orchestrator should:
1. Decompose the prompt into a single delegation task
2. Verify the deliverables against acceptance criteria
3. Write the files into the correct repo folder structure
4. Update the repo README to include the new service

### Step 4: Build a setup.sh deployment script

For every monitoring pack that runs on a Linux server, create a companion `setup.sh` that handles deployment in one shot:

```bash
# Example structure from the PaperCut NG pack
papercut/
├── setup.sh              ← One-command deployment
├── scripts/              ← Health check scripts
├── agent/                ← Zabbix Agent 2 config
├── templates/            ← Zabbix template YAML/XML
└── docs/                 ← Deployment guide
```

The `setup.sh` should:
1. Install Zabbix Agent 2 if missing (via apt, yum, or distro-appropriate method)
2. Configure zabbix_agent2.conf (Server, ServerActive, Hostname)
3. Deploy scripts to `/usr/local/bin/` with `install -m 755`
4. Deploy UserParameter config to `/etc/zabbix/zabbix_agent2.d/`
5. Configure sudoers so the `zabbix` user can run the scripts via NOPASSWD
6. Restart and enable zabbix-agent2
7. Run verification tests (call each script + test via `zabbix_agent2 -t <key>`)
8. Print next steps (import template, link host)

This pattern is reusable across any monitoring pack. The `setup.sh` is the on-ramp — it turns a multi-step manual deployment into a single command.

### Step 5: Verify

After the specialist completes, verify:
- Templates import successfully into Zabbix (or at least parse as valid YAML/XML)
- Agent config files reference the correct paths
- Scripts have proper shebang lines and error handling
- Ports in the template match the service's actual ports
- Trigger thresholds are reasonable (warning before critical)

### Two-Step Script Verification

When testing custom scripts on a target server, use a two-step verification pattern:

**Step 1:** Run the script directly as the `zabbix` user to isolate permission issues from agent issues:
```bash
sudo -u zabbix /usr/local/bin/papercut_health.sh appserver
# → Expected: 1 (running) or 0 (stopped)
```

**Step 2:** Confirm the Zabbix Agent 2 has registered and can execute the UserParameter:
```bash
zabbix_agent2 -t papercut.appserver.status
# → Expected: papercut.appserver.status [s|0|1]
```

This two-step approach surfaces the root cause immediately:
- Step 1 fails → script permission, sudoers, or script bug
- Step 1 passes, Step 2 fails → agent config, include path, or agent restart needed

**In the setup.sh**: After deploying, run this verification loop and print results so the user sees everything working before they leave the SSH session.

### Deterministic UUIDs for Zabbix Templates

When generating Zabbix template YAML programmatically (via Python, etc.), use **deterministic UUIDv4** values.

**Zabbix 7.3+ requires UUIDv4 format.** The import parser validates the version nibble (13th hex digit = `4`) and variant nibble (17th hex digit = `8`/`9`/`a`/`b`). Using `uuid.uuid5()` (which generates v5 UUIDs) **will fail** with `Invalid parameter "/N/uuid": UUIDv4 is expected.`

To generate deterministic UUIDs that are also valid v4:

```python
import uuid, hashlib

def make_uuid(name):
    """Generate a deterministic UUIDv4 from a name string."""
    seed = f"nomma.zabbix.{name}"
    h = hashlib.sha256(seed.encode()).digest()
    # Set version nibble (13th hex char = 4)
    h = bytearray(h)
    h[6] = (h[6] & 0x0f) | 0x40
    # Set variant nibble (17th hex char = 8/9/a/b)
    h[8] = (h[8] & 0x3f) | 0x80
    return uuid.UUID(bytes=bytes(h)).hex  # 32-char hex, no dashes

# Each item gets: uuid=make_uuid("item-appserver")
# Each trigger gets: uuid=make_uuid("trigger-appserver-down")
```

Why deterministic UUIDs matter:
- **Version control** — random UUIDs create a diff on every export, even if nothing changed
- **Reproducibility** — regenerating the template from the same code produces identical output
- **Debugging** — UUIDs are meaningful and traceable back to the source code

Use a consistent namespace prefix (e.g., `nomma.zabbix.<domain>.<name>`) to avoid collisions between templates.

**Important:** UUIDs in Zabbix 7.4 YAML must be **32 hex characters without dashes**. `uuid.uuid4().hex` produces the right format. The `uuid` module's `str()` includes dashes (36 chars) — strip them with `.hex` or `.replace('-', '')`.

**Error messages are progressive** — fix one UUID issue, import the template, the next surfaces for a different element. Start with the template group UUID, then template, then items, then triggers, then valuemaps.

## Auto-Remediation (Service Restart)

For services where the correct action on failure is to restart them, use a **two-trigger architecture** that separates the restart action from the escalation:

```
Trigger A (HIGH):   Service DOWN for N minutes → Action runs restart script
Trigger B (DISASTER): Restart flag = FAILED     → Action sends email alert
```

This keeps each trigger focused and avoids the common mistake of trying to do everything in one trigger+action pair.

### Two-Trigger Architecture

| Layer | Trigger | Purpose | Severity |
|-------|---------|---------|----------|
| Monitor | Native `service.info[<name>,state]` every 60s | Detect stopped state | — |
| Remediate | `min(5m)=6` — stopped for 5 consecutive minutes | Fire restart action | HIGH |
| Escalate | Status flag = `FAILED` — script exhausted retries | Notify admin | DISASTER |

Design rationale:

- **Single debounce, not double** — The Zabbix trigger's `min()` window is the only debounce. The script should NOT add another wait layer. A common mistake is stacking two delays: the trigger waits 5 minutes, then the script waits another 10 minutes, doubling blind time. The script's job is to *recover*, not to re-check. One debounce is enough.
- **Calibrate the window to the service criticality** — 5 minutes is a reasonable default for critical services (school cameras, door access, network core). Use 10 minutes for non-critical services where brief outages are acceptable. Use 2 minutes for high-availability services where every minute of downtime matters. The right number depends on how long you can tolerate blind time.
- **Separate FAILED trigger** — If the restart succeeds, the DOWN trigger auto-resolves and no FAILED alert ever fires. If all retries fail, the FAILED trigger is a separate concern and gets its own severity/action.
- **Manual close on FAILED** — Set `manual_close: YES` on the FAILED trigger so the admin explicitly acknowledges the problem is resolved.

### PowerShell Restart Script Pattern

For Windows services, write a standalone PowerShell script that:

1. Checks service existence — `Get-Service -Name $ServiceName -ErrorAction SilentlyContinue`
2. Exits cleanly if running — no false positive from a healthy service
3. Retries up to M times with delays between attempts
4. Writes a status flag to a file Zabbix reads via UserParameter
5. Logs everything with auto-rotation (1 MB default)
6. Exits with code 0 on success, 2 on failure

**Script structure:**

```powershell
# Parameters (service name, max retries, retry delay, log dir)
# 1. Check service exists
# 2. If running → write "RUNNING" → exit 0
# 3. Write "WAITING" → loop M times: Start-Service → verify → log → sleep
# 4. If success → write "RESTARTED" → exit 0
# 5. If all fail → write "FAILED" → exit 2
```

**Debounce belongs in the Zabbix trigger, not the script.** The trigger's `min()` window is the only debounce. Do not add a `Start-Sleep` in the script — it would stack with the trigger's delay and double downtime. The script's job is to recover, not to re-check.

**Important considerations:**
- Run with `-ExecutionPolicy Bypass` via the Zabbix remote command
- The script is called by a Zabbix Action, not as a regular UserParameter poll
- Status file path must match the UserParameter config on the agent
- Use ASCII encoding for status files (no BOM)
- Log rotation prevents the log from filling the disk

**Encoding and string-parsing pitfalls for Windows PowerShell 5.1:**
- **`$i:` in double-quoted strings triggers PSDrive parsing** — PowerShell 5.1 reads `$i:SUCCESS` as "the variable `SUCCESS` on the `$i` PSDrive", producing `InvalidVariableReferenceWithDrive`. Always use `${i}:` when a colon immediately follows a loop variable in a string: `"Attempt ${i}: SUCCESS"` instead of `"Attempt $i: SUCCESS"`.
- **Em dashes (`—`, U+2014) corrupt on copy to Windows** — Non-ASCII characters that survive fine in the Linux repo get mangled when the script is copied to a Windows server via console copy-paste or PSRemoting (code-page mismatch). Always use plain ASCII hyphens (`-`) in PowerShell script strings, not em/en dashes.
- **Same applies to any `${var}:` where var is followed by a colon** — `$ServiceName:` has the same issue. When in doubt, use `${var}:`.

### Testing Auto-Remediation Scripts

The easiest script to test is one that has **no internal debounce** — because the Zabbix trigger already handled it. When the script has no `Start-Sleep`, testing is immediate:

```powershell
# 1. Stop the service
Stop-Service <ServiceName> -Force

# 2. Run the script directly
& "C:\Program Files\Zabbix Agent 2\scripts\<script>.ps1"

# 3. After retries complete (~90s with 3×20s gaps), check result
Get-Content "C:\ProgramData\Zabbix\<service>\<statusfile>.txt"
# Expected: RESTARTED
```

#### The `-Fast` switch pattern (for scripts with an internal debounce)

If you do have an internal debounce (e.g., the script is used standalone without the Zabbix trigger), add a **`-Fast` switch** that shortens the wait for testing:

```powershell
param(
    ...
    [switch]$Fast   # use short debounce for testing
)

# Replace hardcoded sleep with conditional:
$debounceSeconds = if ($Fast) { 120 } else { 600 }
Start-Sleep -Seconds $debounceSeconds
```

**How it works:**
- Production (Zabbix Action remote command) never passes `-Fast` → uses the full debounce
- Testing (manual run) passes `-Fast` → 2-minute debounce
- The log message includes the actual wait time so output is self-documenting

**Test cycle with `-Fast`:**
```powershell
# 1. Stop the service
Stop-Service <ServiceName> -Force

# 2. Run the script in fast mode
& "C:\Program Files\Zabbix Agent 2\scripts\<script>.ps1" -Fast

# 3. After ~2 min debounce + retries, check result
Get-Content "C:\ProgramData\Zabbix\<service>\<statusfile>.txt"
```

**Pitfalls:**
- Don't forget to update the log message that says "waiting N minutes" — it should use the variable, not a hardcoded string
- The `-Fast` switch only affects the initial debounce, not the retry delays — those stay at production values to test the full retry logic
- Never pass `-Fast` in the Zabbix Action remote command — production must always use the full debounce

### Status Flag File Pattern

The script writes a single-word status to a text file. A UserParameter reads it each poll cycle:

```
UserParameter=<prefix>.restart.status,
  powershell -ExecutionPolicy Bypass -Command
    "try { Get-Content 'C:\\ProgramData\\Zabbix\\<service>\\status.txt'
           -ErrorAction Stop } catch { 'NO_DATA' }"
```

**Status values:**
- `RUNNING` — Service healthy, no restart needed (default state)
- `WAITING` — Script is in the initial wait window
- `RESTARTED` — Service was successfully restarted
- `FAILED` — All retries exhausted, needs manual intervention
- `NOT_FOUND` — Service doesn't exist on this host
- `NO_DATA` — Status file not yet created (first run / file missing)

The FAILED trigger uses `last()="FAILED"` to fire the escalation alert.

### Zabbix Action Setup (Windows)

**Two actions are needed:**

**Action 1 — Remote command (remediate):**
- Condition: Trigger = "Service DOWN" (severity HIGH)
- Operation type: Remote command
- Target: Current host
- Command:
  ```
  powershell -ExecutionPolicy Bypass -File
    "C:\Program Files\Zabbix Agent 2\scripts\<service>_restart.ps1"
  ```

**Action 2 — Email (escalate):**
- Condition: Trigger = "Restart FAILED" (severity DISASTER)
- Operation type: Send message
- Target: Admin user/group
- Include host info, log file path, and last attempt details in the message body

**Windows Agent requirement:** `EnableRemoteCommands=1` must be set in `zabbix_agent2.conf`. Enabled by default in Zabbix Agent 2.

See `references/exacqvision-remediation.md` for a complete working example.

## Windows Agent Deployment with PSK

When deploying Zabbix Agent 2 on Windows Server (2012 R2+) with PSK encryption, use a full-install script that handles the MSI download, PSK provisioning, config, and firewall in one pass.

### Script pattern

The NOMMA-SCRIPTS repo has three scripts covering this:

| Script | Purpose | Action1? |
|--------|---------|----------|
| `Install-ZabbixAgent2-PSK.ps1` | Full install: MSI download → silent install → PSK → config → firewall → service restart → output | ❌ Uses `[CmdletBinding()]` and typed params — interactive PS only |
| `Install-ZabbixAgent2-PSK-Action1.ps1` | Same full install flow but Action1-compatible | ✅ |
| `Deploy-ZabbixAgent2-PSK-Action1.ps1` | PSK-only: assumes Agent 2 is already installed, configures PSK and firewall | ✅ |

**Action1 PowerShell constraint:** Action1's script execution engine rejects advanced function attributes. Any script run through Action1 MUST avoid:
- `[CmdletBinding()]` at any scope — causes `Unexpected attribute 'CmdletBinding'`
- Typed parameters at the top-level `param()` block — `[string]`, `[int]`, `[switch]` cause `The assignment expression is not valid`
- `$PSCmdlet.ShouldProcess()` — Action1 doesn't implement the `SupportsShouldProcess` infrastructure
- Instead: use plain `$var = value` assignments at the top of the script, `$args[0]` for function parameters inside helpers, and execute operations directly without ShouldProcess guards

**Location:** `powershell/Zabbix/` in the [NOMMA-SCRIPTS](https://github.com/l0cky12/NOMMA-SCRIPTS) repo.

### Manual MSI install (one-off, no script)

For a quick one-off install where you don't want to pull down the full script:

1. **Download the MSI** — always use the `-openssl` variant from `cdn.zabbix.com`:
   ```
   https://cdn.zabbix.com/zabbix/binaries/stable/7.4/7.4.12/zabbix_agent2-7.4.12-windows-amd64-openssl.msi
   ```

2. **Install with config properties** — most settings can be passed to `msiexec`:
   ```cmd
   msiexec /i zabbix_agent2-7.4.12-windows-amd64-openssl.msi /qn ^
     SERVER=10.1.2.61 ^
     SERVERPORT=10051 ^
     HOSTNAME=%COMPUTERNAME% ^
     TLSPSKIDENTITY=%COMPUTERNAME%-PSK ^
     TLSACCEPT=psk ^
     TLSCONNECT=psk
   ```
   `/qn` = completely silent, no UI.

3. **Create the PSK file manually** — the MSI does NOT generate one:
   ```powershell
   $randomBytes = New-Object byte[] 32
   $rng = New-Object System.Security.Cryptography.RNGCryptoServiceProvider
   $rng.GetBytes($randomBytes)
   $rng.Dispose()
   $psk = [BitConverter]::ToString($randomBytes) -replace '-', ''
   $psk | Out-File -FilePath "$env:ProgramFiles\Zabbix Agent 2\zabbix_agent2.psk" -Encoding ascii -NoNewline
   ```

4. **Set `TLSPSKFile`** — the MSI doesn't support this property. Edit `zabbix_agent2.conf` and add:
   ```ini
   TLSPSKFile=C:\Program Files\Zabbix Agent 2\zabbix_agent2.psk
   ```

5. **Restart the service**:
   ```powershell
   Restart-Service "Zabbix Agent 2"
   ```

6. **Register in the frontend** — PSK identity (`<hostname>-PSK`) and the 64-char hex value must match what's in the `.psk` file.

### Remote deployment options (beyond Action1)

If Action1 isn't available or you need alternatives:

**Option A — PowerShell Remoting (WinRM)**
```powershell
$scriptBlock = {
    $url = "https://cdn.zabbix.com/zabbix/binaries/stable/7.4/7.4.12/zabbix_agent2-7.4.12-windows-amd64-openssl.msi"
    $msi = "$env:TEMP\zabbix_agent2.msi"
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    Invoke-WebRequest -Uri $url -OutFile $msi
    msiexec /i $msi /qn SERVER=10.1.2.61 SERVERPORT=10051 HOSTNAME=$env:COMPUTERNAME
}
Invoke-Command -ComputerName TARGET-PC -ScriptBlock $scriptBlock -Credential (Get-Credential)
```
Requires WinRM enabled on the target. Check via `Test-WSMan TARGET-PC`.

**Option B — psexec (Sysinternals)**
```cmd
psexec \\TARGET-PC -s cmd /c "powershell -Command \"Invoke-WebRequest -Uri https://cdn.zabbix.com/zabbix/binaries/stable/7.4/7.4.12/zabbix_agent2-7.4.12-windows-amd64-openssl.msi -OutFile %TEMP%\zabbix_agent2.msi && msiexec /i %TEMP%\zabbix_agent2.msi /qn SERVER=10.1.2.61 SERVERPORT=10051 HOSTNAME=TARGET-PC\""
```
Runs as SYSTEM (`-s`). No WinRM needed — just admin credentials and file/print sharing open.

**Option C — GPO Startup Script**
1. Drop the MSI + a batch file on a network share accessible to all target machines
2. Create a GPO → Computer Configuration → Windows Settings → Scripts → Startup
3. Add the batch file. Include a registry check so it only runs once:
   ```batch
   reg query HKLM\SOFTWARE\Zabbix /v InstallOK >nul 2>&1
   if %errorlevel% equ 0 exit /b
   msiexec /i \\server\share\zabbix_agent2.msi /qn SERVER=10.1.2.61 HOSTNAME=%COMPUTERNAME%
   reg add HKLM\SOFTWARE\Zabbix /v InstallOK /t REG_DWORD /d 1 /f
   ```

### Finding the target hostname for Action1

When you only have an IP address (e.g., `10.6.4.95`) and need the hostname to target it in Action1:

```cmd
ping -a 10.6.4.95
```
```powershell
[System.Net.Dns]::GetHostByAddress("10.6.4.95").HostName
```

If reverse DNS returns NXDOMAIN, check:
- **Action1 console** — search by IP or last logged-in user
- **DHCP server** — look up the IP in the lease table
- **Router/switch ARP table** — match the MAC address to known inventory
- **Zabbix auto-discovery** — if the agent is already partially installed and reporting

### MSI error 1603 troubleshooting

When `msiexec` returns exit code 1603 during Zabbix Agent 2 install, the root cause is almost always one of:

1. **Not running as Administrator** — msiexec requires elevation; non-admin callers get 1603 with no log
2. **Stale registry keys** — `HKLM:\SOFTWARE\Zabbix SIA` left from a prior install blocks the MSI
3. **Truncated MSI download** — file on disk is under 5 MB (corrupted download / cached error page)
4. **OS version too old** — Agent 2 requires Windows 10 / Server 2016+; Server 2012R2 (build 9600) is NOT supported
5. **Stale service/process** — a previous partial install left a service registration or running process
6. **SYSTEM lacks Full Control** on `C:\Program Files`

See `references/msi-1603-troubleshooting.md` for the full diagnostic checklist, cleanup snippet, and per-cause fix.

**Key rule:** if the MSI log file doesn't exist after a 1603 failure, the failure happened before msiexec could write — focus on causes 1–4 first.

### Key settings

| Setting | Value | Notes |
|---------|-------|-------|
| Server | `10.1.2.61` | Zabbix server/proxy IP |
| ServerActive | `10.1.2.61:10051` | Active checks target |
| TLSConnect | `psk` | Outbound encryption |
| TLSAccept | `psk` | Inbound encryption |
| TLSPSKIdentity | `<hostname>-PSK` | Matches Zabbix host encryption field |

### PSK lifecycle

1. **Generate** — 32 random bytes → 64-char hex string. Either approach works:

   **Simpler (PowerShell 5+, most common):**
   ```powershell
   -join ((1..32) | ForEach-Object { '{0:x2}' -f (Get-Random -Min 0 -Max 256) })
   ```
   → Lowercase hex. `Get-Random` is sufficient for PSK entropy — Zabbix accepts both uppercase and lowercase.

   **Crypto-grade (PowerShell 3+):**
   ```powershell
   $rng = [System.Security.Cryptography.RNGCryptoServiceProvider]::new()
   $bytes = [byte[]]::new(32)
   $rng.GetBytes($bytes)
   $rng.Dispose()
   [System.BitConverter]::ToString($bytes) -replace '-', ''
   ```
   → Uppercase hex. Use when your security policy mandates FIPS-validated RNG.

   **Python:**
   ```python
   import os; os.urandom(32).hex()
   ```

2. **Write** — Save to `zabbix_agent2.psk` in the agent directory as ASCII, no BOM, no trailing newline beyond the content
3. **Reference** — Config points `TLSPSKFile` at the `.psk` path
4. **Register** — The PSK identity and value must be entered in the Zabbix frontend host encryption settings (both "Connections to host" and "Connections from host" set to PSK)

### Config file rules

- **Never write a UTF-8 BOM.** Zabbix Agent 2 on Windows rejects it. Use `[System.Text.UTF8Encoding]::new($false)` in PowerShell.
- Always back up the existing config before modifying it.
- Strip only the managed keys (`Server`, `ServerActive`, `Hostname`, `TLSConnect`, `TLSAccept`, `TLSPSKIdentity`, `TLSPSKFile`) — leave everything else intact.
- Append a comment marker (`# Managed by ...`) so future runs know which script owns the config.

### Firewall

Restrict inbound TCP 10050 to the Zabbix server IP only — don't open it to `Any`:

```powershell
New-NetFirewallRule -DisplayName "Zabbix Agent 2 - TCP 10050 from Zabbix Server" `
    -Direction Inbound -Action Allow -Protocol TCP `
    -LocalPort 10050 -RemoteAddress $ZabbixServer -Profile Any
```

### MSI download URL pattern

```
https://cdn.zabbix.com/zabbix/binaries/stable/{major.minor}/{version}/zabbix_agent2-{version}-windows-amd64-openssl.msi
```

Always use the `-openssl` variant (not `-gnutls`). Check the latest stable version at `https://cdn.zabbix.com/zabbix/binaries/stable/` before hardcoding.

### Validating Windows PS scripts from Linux

Use `pwsh` (PowerShell Core) to AST-parse Windows PowerShell scripts without running them:

```powershell
$errors = $null
$tokens = $null
$ast = [System.Management.Automation.Language.Parser]::ParseFile(
    "/path/to/script.ps1", [ref] $tokens, [ref] $errors
)
if ($errors) { $errors | ForEach-Object { Write-Host "$($_.Extent.StartLineNumber): $($_.Message)" } }
```

This catches syntax errors, missing closing braces, and parameter mismatches — no Windows VM needed.

## SSL/TLS Certificate Expiry Monitoring

For certificate expiry across mixed Linux + Windows fleets, use a **dual-layer design**: an endpoint layer and a store-scan layer, because each catches what the other misses.

### Layer 1 - Endpoint checks (no scripts, no credentials)

- Use Zabbix's built-in `web.certificate.get` agent item (Zabbix Agent 2) against `host:port` TLS endpoints.
- Define endpoints per host with a host macro `{$TLS.ENDPOINTS}` (comma-separated, e.g. `papercut.nomma.tech:9192,localhost:636`).
- An LLD discovery rule splits the macro into one `web.certificate.get[<endpoint>]` item per endpoint; derived item computes days-to-expiry.
- Adding a new server = link template + set one macro. No template edits, no scripts.
- This is the safety net: it checks the cert actually being served, regardless of where it is stored.

### Layer 2 - Certificate store scan (per-OS scripts)

Endpoint checks miss certs not bound to a listening port. Add a store-enumeration script via UserParameter, tightly scoped to avoid noise:

| OS | Scope | Rationale |
|----|-------|-----------|
| Windows | `Cert:\LocalMachine\My` only | Skip CurrentUser and all CA/Root stores - they contain hundreds of third-party certs you don't own |
| Linux | PEM paths from a `{$TLS.STORE.PATHS}` macro | Exclude system root stores; include app dirs (nginx/Apache conf, app cert dirs) |

- Return JSON from the script; LLD creates one days-to-expiry item per cert (keyed on thumbprint/fingerprint so renewals replace rather than duplicate).

**PKCS#12/PFX keystore special case (PaperCut NG, Java apps):** `.p12`/`.pfx` files need a passphrase to parse (`openssl pkcs12 -nokeys -passin pass:$PASS`). The scan script reads the password from a root-guarded env file (e.g. `/etc/zabbix/tls_check.env`), never hardcoded, and **skips `.p12` silently if the file is missing** - the endpoint check still covers the service. Never block a monitoring pack build on a keystore password dependency.

### Severity ladder for expiry triggers

Use a ladder, not a flat severity - the user sees it coming on the dashboard before it hits their inbox:

| Days to expiry | Severity |
|---|---|
| <= 21 | Warning |
| <= 14 | Average |
| <= 7 | High |
| <= 3 (or expired) | Disaster |

Gate email actions to the top rungs only (High + Disaster) for a small IT team - email on every rung becomes noise that gets ignored. Warning/Average stay dashboard-visible.

### Known cert locations to check in the environment first

Before writing the prompt, discover where certs actually live rather than asking the user: PaperCut NG serves from a PKCS#12 keystore referenced by `server.ssl.keystore` in `server.properties` (see NOMMA vault note / `references/papercut-ng.md`); IIS/Windows uses `LocalMachine\My`; ADCS-issued Linux certs usually live in `/etc/ssl` or app dirs. Check chat history and the user's vault before asking - verified from `/home/liam/My Vault/Hermes/PaperCut NG SSL Certificate Setup.md`.

See `references/ssl-certificate-monitoring.md` for the full design decided with the user (endpoint + store-scan layers, macro conventions, PaperCut keystore handling).

A complete verified implementation of this design lives in `~/Projects/NOMMA-ZABBIX/SSL-Certificates/` (commit a2c3a7d on main: Zabbix 7.4 template with 3 LLD rules, PS 5.1 + bash discovery scripts, both agent configs, deployment guide) - use it as the working reference for future cert-monitoring work instead of rebuilding from scratch. For the Windows-specific deployment script pattern (transactional candidate-first, bounded markers, ANSI-safe config rewrite, JSON-parse functional test), see `references/windows-ssl-deployment.md`.

## Service-Specific Reference

Load the `references/` directory for each service's known ports, services, and quirks:

- `references/active-directory.md` — AD domain controller monitoring (ports 389, 636, 3268, 3269, 88, 464, 53, 123, 135, 445, 139)
- `references/papercut-ng.md` — PaperCut NG print server monitoring (ports 9191, 9192, 9195, 9174)
- `references/docker-stack-recovery.md` — Recovering a crashed Zabbix Docker stack (disk full, wrong port mapping, container restart order, prevention)
- `references/windows-agent-psk.md` — Windows Agent 2 PSK deployment scripts and patterns
- `references/local-zabbix-inventory.md` — Full filesystem map of local Zabbix projects, server IPs, ports, scripts, and templates on this workstation (canonical copies, archives, daily notes, Hermes skills) — use when asked "find everything about Zabbix" or when the AI-Wiki is empty for the topic
- `references/exacqvision-remediation.md` - Complete working example of the auto-remediation pattern (exacqVisionServer, Windows Server 2016, 5-min trigger, 3 retries, email escalation)
- `references/ssl-certificate-monitoring.md` - SSL/TLS certificate expiry monitoring design: endpoint checks via `web.certificate.get` + `{$TLS.ENDPOINTS}` LLD, per-OS store scan, severity ladder, PKCS#12 keystore handling
- `references/zabbix-agent-include-directive.md` - Zabbix Agent 2 `Include` directive path-format bug: why unquoted absolute paths with spaces fail, why quoted absolute paths double the path, and why `Include=.\zabbix_agent2.d\*.conf` (relative) works on any host
- `references/zabbix-agent-include-repair.md` - Post-failure repair workflow for corrupted zabbix_agent2.conf when Include editing goes wrong: extract all Include lines, strip malformed ones, append clean relative form, self-test before restarting

## Operational Troubleshooting

Guide users through Zabbix frontend operational tasks — resolving problems, configuring triggers, and diagnosing UI-level behavior.

### Manual Problem Closure

When a user asks "How do I mark this problem as resolved?" in Monitoring → Problems:

1. **Zabbix auto-closes problems** when the trigger condition goes OK — there is no manual "set as resolved" toggle without the Update popup.
2. Click the blue **Update** link on a problem's row (or tick multiple rows and use the bottom **Update** button).
3. In the popup, a **Close problem** checkbox appears. Tick it and click **Update**. The problem status changes to RESOLVED/CLOSED.
4. If **Close problem** is greyed or absent: the trigger's **Allow manual close** is off.

   **Critical: the problem text IS the trigger name.** A problem row reading "Replica NOMMA-DC2023 (replica): Replication delay is critical" has a trigger with exactly that name. Editing a *different* trigger (e.g. "Hyper-V: One or more replication relationships are unhealthy") does NOT enable Close problem on this row — each problem maps to its own trigger by name.

   To find the right trigger:
   - **Data collection → Hosts → [hostname] → Triggers**
   - Paste the problem text into the **filter** box — if the host has many triggers, this pulls up the exact one
   - Or check the trigger's linked-template path: if the trigger is inherited from a template, the form shows the template name — edit it there to push to all hosts at once

   Once found, tick **Allow manual close** → **Update**. Then **hard-refresh the Problems page (Ctrl+F5)** before reopening the popup — stale page state can keep Close problem greyed even after the trigger is updated.

   **Template override gotcha:** if you enable Allow manual close on the template but the host's copy still shows it off and reverts, the host has a local trigger override. Workaround: edit the trigger directly on the host (not the template) — tick Allow manual close on the host copy and save. The host copy then masks the template inheritance for that setting.

5. The **Update** button stays disabled until at least one operation checkbox is ticked or a message is entered. The error "At least one update operation or message must exist" means no operation is selected.
6. **Caveat:** Closing a problem without fixing the underlying failure means it re-fires on the next trigger evaluation. Always verify the root cause is resolved before closing, or the user will be back in this view after the next poll cycle.
7. **Close problem checkbox vs greyed vs absent:**
   - **Tickable** — this trigger already has Allow manual close enabled. No change needed.
   - **Present but greyed (unselectable)** — the popup opened from a stale Problems page, or the trigger was just changed and the change hasn't propagated. Ctrl+F5 the Problems page and reopen.
   - **Absent entirely** — the trigger has Allow manual close=off. The popup shows Change severity, Suppress, Unsuppress, Unacknowledge, Convert to cause — but no Close problem option. Fix: enable Allow manual close on the trigger as described in step 4.

#### LLD Discovered Triggers and Manual Close

When a problem row is generated by a Low-Level Discovery rule (shown in the trigger form as "Discovered by: [discovery rule name]"), the trigger template is a **trigger prototype** inside the discovery rule. Discovered trigger instances are read-only on the host — you cannot enable Allow manual close on them directly.

**Root cause:** Allow manual close lives on the trigger prototype, not the discovered instance.

**Path depends on where the discovery rule lives:**

- **Discovery rule is local to the host** — Data collection → Hosts → [hostname] → Discovery → [discovery rule name] → Trigger prototypes → open the prototype matching the problem name → tick **Allow manual close** → Update.

- **Discovery rule is inherited from a template** — Even the prototype form on the host is greyed. Edit at the template: Data collection → Templates → [template name] → Discovery → [discovery rule name] → Trigger prototypes → open the prototype → tick **Allow manual close** → Update.

**After saving:** Force the discovery rule to re-run (toggle Disable → Enable in the discovery rule's form) so the discovered instances pick up the change. Then Ctrl+F5 the Problems page.

**Pitfalls:**
- The prototype's macro variables (`{#VMNAME}`, `{@REPLICATIONROLE}`) appear unexpanded in the form — that is normal. They expand when the discovery rule applies them to actual data, and Allow manual close propagates to all discovered instances.
- Opening the discovered trigger's form from the Problems page (clicking the trigger name) goes to the read-only instance form with "Discovered by:" and "Parent triggers" headers. Do not look for Allow manual close there — it is not editable. Navigate via the discovery rule path above.
- A single discovery rule may have multiple prototypes covering different severity levels (critical, delay, warning). Each needs Allow manual close ticked independently.
- If the prototype is edited on a template, the changes apply to all hosts using that template. Scope is global — the user loses the ability to selectively close problems on only one host.

#### Silencing Windows Service False Positives (Trigger-Start Services)

Some Windows services (GoogleUpdaterService, GoogleUpdaterInternalService) are **trigger-start** — their startup type is "Automatic" but they only run during event-driven update checks, then stop. Their normal steady state is "stopped." The standard "Windows services by Zabbix agent" template evaluates *all* Automatic services as needing to be running, which creates a permanent false-positive alert that re-fires every evaluation cycle.

**These cannot be "fixed" on Windows — the service's design is to stop.** The sustainable fix is to exclude them from Zabbix monitoring.

**Surgical exclusion via `{$SERVICE.NAME.NOT_MATCHES}` macro:**

The template "Windows services by Zabbix agent" controls its service discovery via `{$SERVICE.NAME.NOT_MATCHES}`, a regex alternation of services to skip.

At the template level (applies to every host using the template):
1. **Data collection → Templates → Windows services by Zabbix agent**
2. **Macros** tab → Inherited and host macros
3. Find `{$SERVICE.NAME.NOT_MATCHES}` — the default regex looks like `^(?:RemoteRegistry|MMRemoteControl|...)$`
4. Append `GoogleUpdater.*?` as an alternation inside the group, e.g. `^(?:RemoteRegistry|MMRemoteControl|GoogleUpdater.*?)$`
5. **Update**
6. Force discovery re-run: **Discovery** tab → the service discovery rule → **Disable → Enable**
7. Excluded services drop from discovered items and their open problems auto-resolve.

**Per-host override** (avoids template-wide change visible to other teams): add the same macro as a **host-level macro** on the affected hosts only. Data collection → Hosts → [hostname] → Macros → add `{$SERVICE.NAME.NOT_MATCHES}` with the extended regex.

**Common false-positive patterns this applies to:**
| Service | Why it's a false positive |
|---------|--------------------------|
| `GoogleUpdaterService*` / `GoogleUpdaterInternalService*` | Trigger-start, runs only during update checks |
| `Windows Update` / `msauserservice` | On-demand service, not persistent |

## Pitfalls

- **Don't mix template formats** — Zabbix 7.2 uses YAML for import/export, but older versions use XML. Check the user's Zabbix version before creating templates.
- **Agent config placement** — Zabbix Agent 2 config files go in `zabbix_agent2.d/` directory. The include path is set in `zabbix_agent2.conf` via `Include=/etc/zabbix/zabbix_agent2.d/*.conf`.
- **Windows Include directive must be relative** — On Windows, `Include=C:\\Program Files\\Zabbix Agent 2\\zabbix_agent2.d\\*.conf` (unquoted) fails on the spaces, and `Include=\"C:\\Program Files\\...\\*.conf\"` (quoted) doubles the path because the quote becomes a literal character. The only form that works everywhere is `Include=.\\zabbix_agent2.d\\*.conf` (relative, resolves against the config's own directory). Symptom: agent fails to start with `ERROR: Cannot read configuration: cannot include \"C:\\Program Files\\Zabbix Agent 2\\\"C:\\Program Files\\...` — see `references/zabbix-agent-include-directive.md`. For the post-failure repair workflow (config unparseable after Include editing went wrong), see `references/zabbix-agent-include-repair.md`.
- **Script permissions** — PowerShell scripts on Windows need execution policy bypass (`powershell.exe -ExecutionPolicy Bypass -File`). Bash scripts on Linux need `chmod +x`.
- **Trigger severity** — Use WARNING for proactive thresholds (disk >80%, pool >80%), HIGH for imminent problems (disk >95%, pool >95%), AVERAGE for service degradation. Reserve DISASTER for actual service outages.
- **Discovery rules** — Use LLD (Low-Level Discovery) for dynamic items like printers, disks, or site servers. The discovery script returns JSON, the template defines what to do with each discovered item.
- **Windows remote command account** — Zabbix remote commands on Windows run as the Zabbix Agent service account (typically `NT AUTHORITY\NETWORKSERVICE` by default in Agent 2). If the restart script needs elevated permissions (e.g., starting a service that requires SYSTEM), configure the agent to run as `LocalSystem` or a domain service account with the necessary rights. Test with `zabbix_agent2 -t system.run[whoami]` to verify the effective account before debugging why a restart script fails silently.
- **Repo structure drift** — Once you establish the domain-based layout, enforce it with every new service. A flat add to the root directory will quietly break the organizational consistency.
- **Zabbix 7.2+ YAML `value_type` uses string names, not numeric** — In the YAML template format, `value_type` must be a string name: `FLOAT` (0), `CHAR` (1), `LOG` (2), `UNSIGNED` (3), `TEXT` (4). **`CHAR` is correct — `CHARACTER` is not.** Writing `value_type: CHARACTER` produces `unexpected constant "CHARACTER"`. Writing `value_type: 3` (numeric) produces `a character string is expected`. The JSON export format (PaperCut template) accepts quoted strings like `"UNSIGNED"`, but the YAML format uses unquoted string names. Check the template's root format (`zabbix_export:` YAML mapping vs `{` JSON) to know which format to use.
- **Zabbix 7.4: valuemap mapping `value` must be a quoted string** — In valuemap `mappings`, each entry's `value` field (the stored numeric value) must be a YAML **string**, not an integer. `value: 0` fails with `a character string is expected`. Write `value: "0"`, `value: "255"` etc. Zabbix 7.2 accepted both; 7.4 is strict. Always quote valuemap mapping values.
- **Zabbix 7.4: `recovery_mode` accepts only `NONE`, `RECOVERY_EXPRESSION`, or `OK`** — The legacy `EXPRESSION` constant (Zabbix 6.x) produces a parse error on import. For triggers that auto-resolve when the condition clears, use `NONE` (no recovery expression needed — the trigger expression going false is sufficient). For custom recovery logic, use `RECOVERY_EXPRESSION` and provide a `recovery_expression` field. For manual-close triggers (`manual_close: YES`), use `NONE` since the admin closes it in the UI.
- **Template groups need a `uuid` in Zabbix 7.2+ export** — Every entry in `template_groups` requires a `uuid` field. Omitting it produces `Invalid tag "...": the tag "uuid" is missing`. Each group needs its own UUID, distinct from the template UUID.
- **UUIDs must be UUIDv4 in Zabbix 7.3+** — The import parser validates the UUID format. Each UUID must be a valid v4 UUID:
  - 32 hex characters (no dashes)
  - 13th hex digit must be `4`
  - 17th hex digit must be `8`, `9`, `a`, or `b`
  - Example: `4b0bffd8e2f142fdb446b820a2d4d748` (13th=`4`, 17th=`b`)
  - Using `uuid.uuid4().hex` in Python generates valid v4 UUIDs without dashes
  - The old deterministic approach (uuid5, which generates v5 UUIDs) **will not work** — Zabbix rejects them with `Invalid parameter "/N/uuid": UUIDv4 is expected.`
  - Error messages are progressive: fix one UUID issue, the next surfaces. Import errors for different elements appear one at a time, starting with the template group, then template, then items, then triggers, then valuemaps.
  - Use SHA-256 seeding + nibble masking to generate deterministic-but-v4 UUIDs (see the Deterministic UUIDs section above for the code pattern).
- **Cross-platform agent configs** — Windows uses `C:\\Program Files\\Zabbix Agent 2\\zabbix_agent2.d\\`, Linux uses `/etc/zabbix/zabbix_agent2.d/`. If the monitoring pack targets both, document the paths clearly or ship separate config files.
- **server-command vs API** — Some services (PaperCut NG, etc.) have a bundled CLI tool (`server-command`) that runs locally without auth. Always prefer the CLI tool over the HTTP API for Zabbix UserParameter scripts — it avoids auth credential management and works even if the web interface is down. But always verify the actual command names against the running installation — `server-command list-printers` may differ from `server-command get-printers`. Test each command before writing the script.
- **Database type assumptions** — Don't assume an external database service (PostgreSQL, MariaDB). PaperCut NG can use an internal H2 database, meaning there is no separate database process to monitor. The database health is part of the Application Server process. Confirm `database.type` in the service config before adding a DB service check to the template.
- **Three-script pattern for complex services** — Split monitoring scripts by domain, not by everything-in-one. For PaperCut NG, three scripts works well: `papercut_health.sh` (app server, DB, licensing, site servers, disk), `papercut_printers.sh` (printer online/offline/toner/errors), `papercut_activity.sh` (minutes since last job, jobs/hr, jobs/day). This keeps each script focused, testable, and with a single-responsibility dispatch.
- **setup.sh must include a verification loop** — After deploying scripts, agent config, and restarting the agent, the setup script should run a verification loop that:
  1. Calls each script as `sudo -u zabbix` to confirm permissions
  2. Calls `zabbix_agent2 -t <key>` for each UserParameter to confirm agent registration
  3. Prints the results so the user sees everything working before they leave the SSH session
  A setup.sh that silently deploys with no output feels broken — the user has no way to know if it worked.