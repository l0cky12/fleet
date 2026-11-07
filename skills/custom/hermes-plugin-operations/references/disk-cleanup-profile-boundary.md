# Disk-cleanup quick mode: profile-boundary preflight

## Confirmed observation (Hermes Agent v0.19.0, 2026-08-04)

The bundled `disk-cleanup` plugin was enabled with the official CLI against:

```text
HERMES_HOME=/home/liam/.hermes/profiles/orchestrator
```

The plugin's `quick()` implementation removed tracked qualifying files and then recursively removed empty directories below eligible top-level children of `HERMES_HOME`. It pruned selected durable-state names at the top level, but it did not identify or exclude nested Hermes profile roots.

## Why this matters

The profile home contained a nested profile subtree:

```text
/home/liam/.hermes/profiles/orchestrator/home/profiles/tutorial-engineer/
```

A single `/disk-cleanup quick` invocation logged deletion of empty directories under that subtree (for example `sessions`, `memories`, `cron`, `hooks`, `plans`, and `skills/.hub/*`). This conflicts with a task boundary that forbids modifying another profile, even though the paths were lexically below `$HERMES_HOME`.

The same audit run also removed empty directories under the profile's internal `home/.cache/uv` subtree. The tracked `temp` file was absent; it was logged as `STALE`, not physically deleted.

## Preflight requirement

For destructive disk-cleanup work with profile-isolation requirements:

1. Inspect the installed `quick()` logic, including its empty-directory traversal and exclusion sets.
2. Inventory whether `$HERMES_HOME` contains nested `profiles/`, project workspaces, package caches, checkouts, or other excluded-by-policy paths.
3. Do not rely on `/disk-cleanup dry-run` alone: it previewed tracked-file candidates but did not list eligible empty directories.
4. If traversal can reach a forbidden subtree, do not invoke quick mode. Report the implementation/scope mismatch and seek an updated plugin or a user-approved change in scope.
5. After a permitted run, require the audit `QUICK_SUMMARY` record before reporting completion. If it is absent, treat the operation as incomplete even if individual deletion records are present.

## Evidence artifacts from the observed run

```text
$HERMES_HOME/disk-cleanup/cleanup.log
$HERMES_HOME/disk-cleanup/tracked.json
```

Audit vocabulary:

- `STALE:` tracked path was absent and removed only from in-memory tracking until a completed state save.
- `DELETED: ... (empty dir)` is a directory deletion, not evidence of freed file bytes.
- `QUICK_SUMMARY:` is the completion record with file count, directory count, and reclaimed bytes.
