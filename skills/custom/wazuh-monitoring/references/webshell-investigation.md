# Webshell Investigation

Determine whether a PHP file in the webroot is a test artifact or a real compromise.

## Workflow

### 1. Check content

```bash
cat /path/to/suspicious.php
```

- `<?php eval($_POST[1]);` — the classic minimal test/compromise webshell. Accepts arbitrary code execution via POST parameter `1`.
- `<?php system($_GET['cmd']);` — command-execution webshell.
- Base64-decoding, file-upload, or backconnect patterns — real compromise.
- `phpinfo()`, `echo "test"` — likely benign test file.

### 2. Check ownership

```bash
stat /path/to/suspicious.php
```

- **root-owned** — the file was created by someone with root shell access (SSH, console). This rules out web-application RCE, which writes as `www-data` (or the web server user). Points to intentional creation by a sysadmin testing, OR a post-exploitation step by an attacker who already gained root.
- **www-data** — created through a web vulnerability. Strong indicator of real compromise (unless the file is a known application artifact).
- **application user** (e.g., `snipeit`) — could be application-generated (cached templates, framework files) — cross-reference with known application behavior.

### 3. Cross-reference with shell history

```bash
grep -rn "suspicious" /root/.bash_history /home/*/.bash_history 2>/dev/null
```

If the creating `echo` or `cat` command appears in history, the file was intentionally created by a user — likely a test file.

### 4. Cross-reference with known activity

Correlate the file's **birth timestamp** (`stat` → `Birth`) with:
- Known testing sessions (rule development, pentesting, monitoring setup)
- Other alerts on the same host at the same time
- Recent SSH logins (`last`, `w`, `journalctl -u sshd`)

### 5. Check for sibling files

```bash
find /var/www/html -name "*.php" -newer /var/www/html/index.php -mtime -30 2>/dev/null
```

Multiple unexpected PHP files = stronger compromise signal. A single file named `it-test.php` or similar ad-hoc name with matching timestamp = test artifact.

### 6. For `eval($_POST[...])` specifically

The classic one-liner `<?php eval($_POST[1]);` is the textbook test payload used to validate WAF/Wazuh/FIM detection rules. If owned by `root` and the creation timestamp matches rule-development activity, treat as a test file. But it is a **working backdoor** regardless — anyone who can reach the URL can execute arbitrary code as the web server user. Remove it even if it's yours.

### Decision

| Evidence pattern | Verdict | Action |
|---|---|---|
| Root-owned, shell history shows creation, timestamp matches testing | Test artifact | Delete the file, close as confirmed false positive |
| Root-owned, no history, no known testing session | Possible post-exploit | Preserve copy, check `last`/`w`, container processes, rotate credentials |
| www-data owned | Real compromise | Preserve copy, contain host, triage webapp, rotate all credentials |
| App-owned, known framework path | Benign | Ignore or add to ignore list |

## Pitfalls

- **Access time updates on `cat`** — the `atime` timestamp you see after running `cat` is from your own read, not the original access pattern. Use `stat`'s `Birth`/`Modify` timestamps for forensic timeline.
- **Empty history doesn't prove anything** — bash appends to history only on logout (`~/.bash_logout`) or with `PROMPT_COMMAND`/`history -a`. An active session's commands may not be in the file yet.
- **EICAR is not a test webshell** — if you use EICAR to test detection, it is a known malware string, not a PHP file. A file named `it-test.php` containing `eval($_POST[1])` is a real working webshell that happens to be yours. Treat it with the same removal urgency as a real one.
- **FIM rules catch the file creation** — a newly created PHP file in the webroot triggering rule 100973 (or similar) is expected behavior for both test and real webshells. The rule works correctly; the classification is a separate analysis step.

## Related

- `wazuh-monitoring` SKILL.md — Alert Batch Triage section (groups Wazuh alerts by rule, produces verdicts)
- `wazuh-monitoring` references/rootcheck-rule510-triage.md — Rootcheck trojan detection workflow
- FIM rule 100973 — detects new PHP files in webroot (see wazuh-monitoring SKILL.md, custom rule IDs)