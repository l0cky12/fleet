# Profile Export / Backup

Use this pattern when the user wants all Hermes profiles (SOUL.md, config.yaml, profile.yaml, skills/) copied to a structured resource or backup directory.

## Directory layout target

```
~/Resource/hermes/<profile-name>/
├── SOUL.md
├── config.yaml
├── profile.yaml
└── skills/
    ├── <category>/
    │   ├── DESCRIPTION.md
    │   ├── <skill-name>/
    │   │   └── SKILL.md
    │   └── ...
    └── ...
```

## Discovery steps

1. **Find profile roots.** List `~/.hermes/profiles/` — each subdirectory is a profile. Note symlinks (e.g. `frontend-engineer`) and resolve them; skip broken symlinks.
2. **Check for core files.** Every profile should have `SOUL.md`, `config.yaml`, `profile.yaml`. If one is absent, record it.
3. **Check for skills.** Profiles may have a `skills/` directory with category subdirectories. Some profiles may have no skills.
4. **Exclude profiles to skip on principle:** the active orchestrator profile (unless the user explicitly asks for it), broken symlinks, `MCP/` and `Skills/` directories that aren't actually profiles.

## Copy commands

```bash
src="/home/liam/.hermes/profiles/$PROFILE_NAME"
dst="/home/liam/Resource/hermes/$PROFILE_NAME"
mkdir -p "$dst/skills"
cp "$src/SOUL.md" "$dst/SOUL.md"
cp "$src/config.yaml" "$dst/config.yaml"
cp "$src/profile.yaml" "$dst/profile.yaml"
if [ -d "$src/skills" ] && [ "$(ls -A "$src/skills" 2>/dev/null)" ]; then
    cp -r "$src/skills/"* "$dst/skills/"
fi
```

Batch over all profiles with a loop; this is faster than one-by-one delegation.

## Verification

- For each profile folder in the target, assert the 3 core files exist.
- Recursively list or tree a sample profile (e.g. `profile-builder`) to confirm the structure matches the user's example.
- Count profiles, core files, and skill categories to verify completeness.
- If the user provided an exact example tree (e.g. `profile-builder/` with `SOUL.md`, `config.yaml`, `profile.yaml`, `skills/...`), compare the actual output against it rather than assuming a generic layout.

## Common pitfalls

- **Broken symlinks:** `frontend-engineer` may symlink to a nonexistent path. Skip it and report the gap.
- **Pre-existing target data:** If a profile folder already exists in the resource directory (e.g. from a prior export), `cp` overwrites files but does not remove files that were in the old copy but not in the new one. Use `rsync -a --delete` or `cp -r` with a clean slate if an exact mirror is needed.
- **`orchestrator` profile:** The active session profile can be exported, but be careful not to copy runtime state (caches, logs, cron, memories) — only the 3 core files plus skills/.
- **Cross-profile write guard:** The export target (`~/Resource/hermes/`) is not under `.hermes/profiles/`, so the cross-profile guard does not trigger. No `cross_profile=True` is needed.
