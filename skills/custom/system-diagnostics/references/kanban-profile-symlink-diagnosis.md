# Kanban Profile Dispatch Failure — Filesystem-Structural Root Cause

When a profile "should" work (exists in `hermes profile list`, has kanban toolset, valid config)
but its cards keep auto-blocking / giving up, the cause is often **structural, not config** —
a leftover artifact from a prior repair. Check this BEFORE jumping to description-mismatch or
model analysis.

## The core defect: a stray self-referential symlink

A profile directory may contain a symlink named after itself that points at a **git-tracked
backup copy** of the same profile, usually under a `Resources/` tree. Real example:

```
/home/liam/.hermes/profiles/frontend-engineer/          <- LIVE profile (healthy)
└── frontend-engineer -> /home/liam/Resources/Resources/hermes/profiles/frontend-engineer  <- STRAY
```

This is the fuse that caused the recurring "broken symlink pointing to a dead path" failure.
The catch: the target exists *today*, so `find -xtype l` reports **no broken links** — the
hazard is invisible to a naive broken-link check. Any tool that walks the profile directory
(skill scan, curator, kanban worker spawn, `--profile` resolution) can recurse into the backup,
pick up stale skills/config, or hit a dangling link the moment the backup path moves — which
auto-blocks the kanban card as a `gave_up` / `spawn_failed`.

## Detection (free and certain — do this first)

```bash
# No broken links reported here does NOT clear the profile; symlinks still need resolving:
find <profile_dir> -maxdepth 1 -type l -exec readlink -f {} \;

# Confirm a symlink resolves to a DIFFERENT directory than the live profile (a real backup),
# rather than pointing at the profile itself:
stat -c '%d:%i %n' <profile_dir> <profile_dir>/<same-named-symlink>
#   different dev:inode => separate backup target => stray artifact
```

Then check the secondary defect: a **stale model reference**.

```bash
grep -n "Primary model\|codex\|deepseek" <profile>/SOUL.md
# and compare `description:` in profile.yaml / SOUL.md against `model.default` in config.yaml.
# config.yaml wins for dispatch, but description-reading spawn paths inherit the stale ref.
```

## Remedy

```bash
# Remove the stray self-referential symlink. The backup copy is intact + git-tracked — nothing is lost.
rm <profile_dir>/<same-named-symlink>

# Verify the spawn path the dispatcher actually uses:
hermes profile show <profile>          # should resolve cleanly, no symlink walk
hermes profile list | grep <profile>
# Confirm profile has its own .env with the API key, and `kanban` is in config.yaml toolsets.
```

## Prove it with a smoke test

```bash
hermes kanban create "smoke test <profile> worker" --assignee <profile> \
  --body "Verify the worker spawns and calls kanban_complete. No real work."
hermes kanban watch   # should flow ready -> running -> done; NOT gave_up
```

This isolates "dispatch genuinely fails" from "dispatch succeeds but the task was hard."
If the smoke test passes after removing the symlink, the recurring `gave_up` was the symlink.

## Why the smoke test must be run by the user, not the diagnostic session

Kanban writes are blocked in `delegate_task` child contexts ("delegate_task child contexts cannot
mutate Kanban tasks or boards"), and per Liam's standing rule, state/config changes need his
explicit approval. The read-only diagnostic session returns the *recommendation* + exact command
block; the user runs the rm + smoke test, or the orchestrator re-delegates a root-cause->fix->verify
pass with `approval_required: true`.
