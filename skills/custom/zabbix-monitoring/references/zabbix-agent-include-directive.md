# Zabbix Agent 2 Include Directive: Path Format

## The bug

Zabbix Agent 2 prepends its config file's directory to the `Include` value. This means:

- `Include=C:\Program Files\Zabbix Agent 2\zabbix_agent2.d\*.conf` (unquoted, spaces) → parse error: `cannot include "C:\Program Files\Zabbix Agent 2\"C:\...` — the space acts as a delimiter
- `Include="C:\Program Files\Zabbix Agent 2\zabbix_agent2.d\*.conf"` (quoted) → **doubled path**: `C:\Program Files\Zabbix Agent 2\"C:\Program Files\Zabbix Agent 2\zabbix_agent2.d\*.conf"` — the quotes are treated as literal characters, not as quoting

## The fix

Use a **relative path** that resolves against the config file's own directory:

```ini
Include=.\zabbix_agent2.d\*.conf
```

No spaces, no quotes, no platform assumptions. Works on any host regardless of install path.

## Why this happens

Zabbix Agent 2's config parser processes `Include=` as:
1. Take the value after `=`
2. If it does not start with `/` or a drive letter, prepend the config file's directory
3. Expand globs

For `Include=.\zabbix_agent2.d\*.conf`: the `.` is the config directory, so the resolved path is `C:\Program Files\Zabbix Agent 2\.\zabbix_agent2.d\*.conf` → `C:\Program Files\Zabbix Agent 2\zabbix_agent2.d\*.conf`. The `.\` is harmless and the path resolves correctly.

For `Include="C:\Program Files\Zabbix Agent 2\zabbix_agent2.d\*.conf"`: the value starts with a quote + drive letter, which passes the "starts with drive letter" check, so no directory is prepended. But the literal quote character is part of the path, producing `"C:\...` as the actual file path — which doesn't exist, and the agent error message shows the doubled path confusingly.

## Verified on

- Zabbix Agent 2 v7.4.12 (Windows, Action1-deployed)
- Error message: `cannot include "C:\Program Files\Zabbix Agent 2\"C:\Program Files\Zabbix Agent 2\zabbix_agent2.d\*.conf"": CreateFile ...`

## Remediation function

A deploy script that manages `zabbix_agent2.conf` should include a function that detects and strips both broken absolute-forms before appending the relative one. This is detailed in the `action1-powershell` skill under "Config file Include directive: always use relative paths".

## Cross-reference

- `action1-powershell` skill: `Ensure-IncludeDirective` function pattern in the Embedding Companion Files section
- Pitfall: check the `action1-powershell` skill's pitfalls list (pitfall #8)
- `references/zabbix-agent-include-repair.md` — post-failure repair workflow when Include editing has already gone wrong (config unparseable, agent won't start)
