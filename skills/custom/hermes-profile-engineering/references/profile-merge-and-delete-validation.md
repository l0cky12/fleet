# Profile Merge and Source Deletion Validation

Use this evidence pattern when consolidating a specialist profile into an existing target and removing the explicitly named source.

1. Inspect both profiles before editing: `SOUL.md`, `config.yaml`, `profile.yaml`, all local `SKILL.md` files, and non-secret metadata. Do not copy credentials, sessions, memories, cron state, caches, locks, or unrelated files.
2. Combine responsibilities into one coherent target `SOUL.md`; preserve the target model/provider and safety controls unless the user explicitly requests changes.
3. Copy relevant class-level skills into target-local directories. Compare the source and target skill bytes before source deletion with `cmp` or SHA-256.
4. Set and verify the target serialized tool allowlist. For a narrow local specialist, inspect both `platform_toolsets.cli` and effective `hermes tools list`; when the CLI cannot run, use Hermes source resolution (for example `_get_platform_tools`) only as a structural fallback and label runtime validation blocked. Do not infer effective isolation from YAML alone.
5. Before editing, hash the target cron directory and any preserved MCP/config blocks. After editing, assert the target cron files and preserved MCP state are byte-for-byte unchanged unless the user explicitly requested their modification. Never copy source cron state.
6. Run target-scoped `config check`, `tools list`, `skills list`, and `mcp list`, followed by a harmless no-tool smoke query. Capture smoke exit status independently from structural validation. A custom/static smoke that merely parses config or classifies fixture evidence is not a Hermes runtime smoke; report it as supplemental validation when the real launcher is blocked.
7. Delete only the exact source profile path after all checks pass. Immediately assert the source path is absent and target `SOUL.md`, `config.yaml`, copied skills, cron state, and MCP state remain present.

If the `hermes` launcher or `python` is not on `PATH`, diagnose first and invoke the existing Hermes virtualenv explicitly, for example:

```bash
PYTHONPATH=/path/to/hermes-agent \
HERMES_HOME=/absolute/path/to/target-profile \
/path/to/hermes-agent/venv/bin/python \
/path/to/hermes-agent/hermes config check
```

A missing dependency under system Python is a validation-environment issue; retry with the existing Hermes venv rather than installing into a profile. Report optional warnings separately from pass/fail results.

## CLI-unavailable removal (alternate path)

When `hermes` itself is broken (venv symlinks point at nonexistent runtimes, missing packages, dead `/home/user` paths in containerized environments), use this archive+roster cleanup workflow instead:

1. **Archive the profile directory** — move, never delete outright:
   ```bash
   mkdir -p ~/.hermes/backups/removed-profiles
   mv ~/.hermes/profiles/<name> ~/.hermes/backups/removed-profiles/<name>-$(date +%Y%m%d)
   ```

2. **Find registry references** — grep for the profile name to catch all durable references:
   ```bash
   grep -rl "<name>" ~/.hermes/ --include="*.yaml" --include="*.json" -s 2>/dev/null \
     | grep -v backups | grep -v removed-profiles
   ```

3. **Clean bot relay roster** — the `bot_relay/roster.json` holds an `agents` array where each entry has a `profile` field. Remove the entry by filtering:
   ```bash
   python3 -c "
   import json
   p='/home/hermeswebui/.hermes/bot_relay/roster.json'
   d=json.load(open(p))
   d['agents']=[a for a in d['agents'] if a.get('profile')!='<name>']
   json.dump(d,open(p,'w'),indent=1)
   "
   ```

4. **Verify post-removal state**:
   - The profile directory is absent from `~/.hermes/profiles/`
   - `grep "\"profile\": \"<name>\"" ~/.hermes/bot_relay/roster.json` returns nothing
   - Remaining mentions are historical chat sessions, skillspector baselines, and similar inert artifacts — not active references the dispatcher will follow.

5. **Restart** the gateway/webui so the roster reloads without the removed profile.

### Pitfalls

- Do NOT permanently `rm -rf` the profile — archive it. A restore is then: `mv <backup> ~/.hermes/profiles/<name>` + re-add the roster entry.
- Session logs and skillspector baselines mentioning the old profile name are harmless — they are historical artifacts, not live routing entries. Only `/events` and `/roster.json` matter for dispatch.
- The roster.json entry format is an `agents` array at the top level. Each entry has `profile`, `handle`, `description`, `connection_id`, `connection_label`, `title`. Remove by `profile` field, not by handle (handles can collide).
- When multiple profiles are being removed, process each one fully (archive + roster cleanup) before moving to the next — don't batch the archive then batch the roster edits, or a mid-batch failure will leave a live roster pointing at an archived directory.
