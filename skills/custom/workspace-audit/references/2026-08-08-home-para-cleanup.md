# Home PARA Cleanup Runbook — 2026-08-08

Session: full `/home/liam` cleanup per Liam's PARA convention. Scope = home root
entries + the 4 PARA folders; never dotfiles. Approved scope: A (archive junk) +
B (move reference docs to Resource) + C (reconcile PARA dirs) including merging
`Resource`/`Resources`.

## Resulting canonical PARA layout

```
/home/liam/Projects/   active work (incl. merged resume, todo-list-app)
/home/liam/Area/
/home/liam/Resource/   SINGULAR - live AI-Wiki, docker-container/webtop, hermes + merged scripts/research + Reference-Docs/
/home/liam/Archive/    everything stored here is COMPRESSED (tar.xz for code/text)
```

## What was done

- **A) Junk → archive:** 16 one-off scratch files (tasks_*.py, move_report*.json,
  target_lists.json, wiki-*append.md, resume-review scripts, 0-byte test file)
  → `Archive/home-root-cleanup-2026-08-08.tar.xz`; originals `rm -f`.
- **B) Reference docs → Resource:** 12 docs/scripts → `Resource/Reference-Docs/`
  (Entra, PaperCut, Wazuh, Help Desk, BASIC Stamp, Deploy-PhishingGame.ps1,
  audit report, SOUL.md, prompts).
- **C) PARA reconcile:**
  - `projects/{resume, todo-list-app}` → `Projects/`; rmdir empty `projects/`.
  - `rmdir` empty `workspace/`.
  - merged `Resources/*` → `Resource/` (28 entries, no collisions) then rmdir
    `Resources/`.
  - `PARA/` archived → `Archive/para-nomma-stale-2026-08-08.tar.xz`, then removed.

## Leftover / unresolved

- **Root-owned `PARA/` shell remained** (28K stale `init.sql`, owned by root):
  `tar` archived it fine, but `rm -rf` hit Permission denied. Needs `sudo rm -rf
  /home/liam/PARA` — NOT run without explicit user approval.

## Commands worth keeping

- Collision check before a merge:
  `comm -12 <(ls -A /home/liam/Resource | sort) <(ls -A /home/liam/Resources | sort)`
- Compact archive: `tar -cJf /home/liam/Archive/<name>-<date>.tar.xz <paths>` then
  `rm` the source.
- Verify archive: `tar -tJf <archive>.tar.xz`.

## Key gotchas hit

1. `for f in $DOCS` **word-split filenames with spaces** → half the docs silently
   never moved. Fix: explicit quoted `mv "Name With Spaces" target` per file.
2. Two PARA-named resource folders existed (`Resource` singular + `Resources`
   plural). Keeping the singular one protects the live wiki/webtop/hermes paths.
3. Root-owned content blocks `rm` but not `tar` — requires sudo for deletion.
