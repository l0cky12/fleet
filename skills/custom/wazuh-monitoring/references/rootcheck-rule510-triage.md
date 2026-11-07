# Rootcheck rule 510 triage — false positive investigation

Rule 510 (`level 7`, `groups: ossec,rootcheck`) is Wazuh's generic host-based anomaly detection. It fires when rootcheck finds:

- **Linux:** Suspicious strings in binaries (trojan signature match)
- **Windows:** NTFS alternate data streams (ADS), hidden files, SUID-like perms

This rule is **high false positive** — the generic signature patterns (`bash|file\.h|proc\.h|/dev/ttyo|/dev/[A-Z]|/dev/[a-s,uvxz]`) match innocent strings in legitimate binaries. Investigation is always required before treating the alert as real.

## Linux investigation workflow

### 1. Hash comparison (primary evidence)

```bash
sha256sum /usr/bin/<flagged-file>
```

### 2. Package verification

Identify the owning package and verify against Debian's recorded checksums:

```bash
dpkg -S /usr/bin/<flagged-file>          # which package owns it?
dpkg -V <package-name>                   # verify all files in package
```

- **Empty output from `dpkg -V`** = every file in the package matches what Debian shipped. The flagged file is clean.
- **Non-empty output** = a file differs from the package manifest. Investigate further (hash on VirusTotal, compare with distro repo).

### 3. Identify which signature element matched

Rootcheck greps the raw binary. Run the same regex to see which string tripped it:

```bash
strings -a /usr/bin/<flagged-file> | grep -iE 'bash|file\.h|proc\.h|/dev/ttyo|/dev/[A-Za-z]'
```

Common false positive matches:

| String | Why it's in the binary | Verdict |
|--------|----------------------|---------|
| `BASH_ENV` | Shell environment variable — chsh lists shells from `/etc/shells`, which includes `/bin/bash` | Benign |
| `/dev/null` | Standard file descriptor target | Benign |
| `bash` in help text / man page excerpt | Embedded usage strings | Benign |
| `file.h` or `proc.h` in debug symbols | Development headers linked in | Benign (debug build) |
| `/dev/tty*` | Terminal access in interactive tools | Usually benign |

### 4. File metadata check

```bash
stat /usr/bin/<flagged-file>
```

Compare mtime/ctime against the package install date (`ls -la /var/lib/dpkg/info/<package>.list`). If timestamps match the package install, it's the original file.

### 5. Wider sweep

```bash
# Check all system binaries against package hashes
sudo apt install debsums -y
sudo debsums -c

# Check for unexpected SUID binaries
find / -perm -4000 -type f 2>/dev/null

# Check recent modifications in system dirs
find /usr/bin /usr/sbin /bin /sbin -mtime -7 -type f 2>/dev/null | sort
```

## Windows investigation workflow

### 1. Enumerate all alternate data streams

```powershell
# List all files and their streams
Get-ChildItem '<target-dir>' -Recurse -File |
    ForEach-Object { Get-Item -LiteralPath $_.FullName -Stream * -ErrorAction SilentlyContinue } |
    Where-Object { $_.Stream -ne ':$DATA' } |
    Select-Object FileName, Stream, Length | Format-List
```

### 2. Recognize known-benign stream names

| Stream name | Origin | Typical size | Verdict |
|-------------|--------|-------------|---------|
| `Zone.Identifier` | Windows mark-of-the-web — every downloaded file | ~26 bytes | Benign |
| `Win32App_1` | Intune Management Extension — Win32 app deployment artifact | 0 bytes or small | Benign (if Intune managed) |
| `:Oplock` | Internal NTFS operation | 0 bytes | Benign |

### 3. Inspect suspicious stream contents

```powershell
Get-Content '<file-path>' -Stream '<stream-name>'
```

- Intune artifact streams are typically empty or contain installer metadata
- Zone.Identifier contains `[ZoneTransfer]\nZoneId=3`
- Any stream containing executable code, scripts, or unknown binary content → escalate

### 4. Correlate with deployment history

- Check `Get-Item '<path>' | Select CreationTime, LastWriteTime`
- Compare with known Intune deployment dates, software installs, or patching windows
- Check if Intune Management Extension is present: `Test-Path 'C:\Program Files (x86)\Microsoft Intune Management Extension'`

### 5. Fleet-wide check

In Wazuh dashboard, search for the same alert pattern across all agents:

```
rule.id:510 AND data.title:*Alternate*data*stream*
```

If the same `Win32App_1` pattern appears on multiple Intune-managed machines, it confirms a fleet-wide FP and justifies a content-based suppression rule.

## Suppression via local rules

### Linux — suppress specific file (content-based match)

Append to `/var/ossec/etc/rules/local_rules.xml`:

```xml
<group name="local,rootcheck,">
  <rule id="100100" level="0">
    <if_sid>510</if_sid>
    <field name="data.file">/usr/bin/chsh</field>
    <description>Suppressed FP: chsh BASH_ENV string match (dpkg -V clean).</description>
  </rule>
</group>
```

### Windows — suppress specific stream name (content-based match)

```xml
<group name="local,rootcheck,">
  <rule id="100101" level="0">
    <if_sid>510</if_sid>
    <match>:Win32App_1'</match>
    <description>Suppressed FP: Intune Win32App ADS leftover (deployment artifact).</description>
  </rule>
</group>
```

To scope to a single agent, add `<hostname>AGENT-NAME</hostname>`.

### Apply and verify

```bash
# Test the rule parses
/var/ossec/bin/wazuh-logtest
# Paste the original full_log line — should show rule 100100 at level 0

# Restart manager
sudo systemctl restart wazuh-manager

# Confirm no errors
sudo grep -i error /var/ossec/logs/ossec.log | tail
```

### The safety net

Suppressing rule 510 for a specific file/pattern is safe because:

- **Syscheck (FIM)** independently monitors the same files — hash changes still fire rule 550+ series regardless of rootcheck suppression
- **Package verification** (`dpkg -V`, `debsums -c`) catches file replacement when run as a periodic check
- Rule 510 suppression only suppresses rootcheck's *generic string scan* — not the integrity monitoring that detects actual file replacement

## Verdict matrix

| Evidence | Verdict |
|----------|---------|
| `dpkg -V` clean, `strings` match is a known FP (BASH_ENV, /dev/null) | **FALSE POSITIVE** — high confidence |
| `dpkg -V` clean, `strings` match is unknown/unusual | **FALSE POSITIVE** — medium confidence (document the match) |
| `dpkg -V` dirty, hash differs from distro repo | **REAL COMPROMISE** — escalate immediately |
| Windows ADS is `Win32App_1` or `Zone.Identifier` on Intune-managed host | **FALSE POSITIVE** — high confidence |
| Windows ADS is unknown name, stream contains executable content | **SUSPICIOUS** — copy stream, hash, investigate |

## Action1-ready script

For deploying the Windows ADS investigation across remote endpoints, see the Action1-compatible script at `scripts/ads-audit-action1.ps1`.
