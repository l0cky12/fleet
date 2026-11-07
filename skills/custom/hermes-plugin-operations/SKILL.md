---
name: hermes-plugin-operations
description: "Use when safely operating Hermes plugins with side effects."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [hermes, plugins, profiles, operations, safety, validation]
    related_skills: [hermes-agent, hermes-extension-discovery, system-diagnostics]
---

# Hermes Plugin Operations

Use when enabling, disabling, configuring, or invoking a Hermes bundled or installed plugin, especially one with filesystem, network, scheduling, or lifecycle-hook side effects.

## Core rules

- Load the `hermes-agent` skill and consult current official docs plus the installed CLI/source. Use the official CLI/UI for plugin state changes; never hand-edit `config.yaml`.
- Treat `$HERMES_HOME` as a security boundary only after verifying its real path. Confirm the CLI resolves its config inside the intended profile before changing state.
- Do read-only discovery first: plugin provenance/version/status, current enablement, requested profile home, state/audit locations, and applicable lifecycle hooks.
- Enable only the approved plugin. Re-list enabled plugins afterward and read back the relevant config value.
- Do not broaden an approved action into upgrades, restarts, installs, deep modes, manual deletion, or unrelated repair.

## Install-state management and scanner false-positive bypass

When a plugin install is blocked by the security scanner with findings, the correct response is to inspect the findings — not to abandon the install or silently accept the block.

**Scanner block workflow:**

1. Run `hermes plugins install <name>`. The installer reports findings (CRITICAL, HIGH, etc.) with file paths and a truncated YAML report.
2. Read every finding path in the scan report. Determine each path's nature:
   - Test fixtures, benchmark scaffolding, sample code, or `.git` internals — **not runtime code** — are false positives.
   - Runtime code (entry points, imports, source handled by the plugin's actual load path): real findings that need assessment.
3. For false-positive findings only: run `hermes plugins install --post-scan-verdict install <name>` to proceed past the scanner block.
   - The `--post-scan-verdict` flag only skips the scanner gate; all other install steps (copy, register, dependency check) still run.
   - A prior attempted install leaves a partially-downloaded registration that blocks retry. Reset with `hermes plugins remove <name>` before retrying.
4. Verify the plugin loaded: `hermes plugins list` (shows all) and `hermes plugins list --enabled` (shows runtime state).
5. Spot-check the installed plugin directory at `$HERMES_HOME/plugins/<name>/` — confirm source files exist and the structure matches expectations from the plugin's documentation. A loaded plugin with a missing or stub entry point will register but silently do nothing.

**Unsuccessful-install recovery:** `hermes plugins remove <name>` followed by a fresh install. The remove hooks clean the partial registration while preserving unrelated plugins.

## Profile state isolation

Some plugins store their pairing, credential, or operational state using `get_hermes_home()` — resolving it to each profile's own directory. Conduit stores its pairing data (`conduit-push.json`), phone database, location database, and settings at the profile home. When a secondary profile runs its own gateway (`hermes -p <name> gateway run --force`), its `get_hermes_home()` resolves to `~/.hermes/profiles/<name>/` — it sees **none** of that state. Tools whose availability checks depend on that state (e.g. `conduit_call_user` reads `client.load_state()`, which returns `None` when the state file is missing) silently disappear from that profile's session catalog.

**Fix — symlink the state files from the primary profile home into the secondary:**

```bash
cd ~/.hermes/profiles/<secondary>/
for f in ~/.hermes/conduit-*.json ~/.hermes/conduit-*.sqlite3*; do
  [ -e "$f" ] && ln -sfn "$f" "./$(basename $f)"
done
```

This sets the secondary profile to read the same data as the primary. Conduit (or any plugin using `get_hermes_home()` state) becomes fully available after a gateway restart.

**Pitfall — the symlinks survive but the source moves.** If the primary profile is ever reconfigured or the state is regenerated, the secondary's symlink may point at a stale or overwritten file. Re-run the symlink loop after any significant state change on the primary.

**Pitfall — profile home is not always `<profiles>/<name>/`.** An agent run may resolve `get_hermes_home()` to `<profiles>/<name>/home/` (the shim layout) instead of the profile root. When one location does not fix a missing tool, symlink the state files into BOTH the profile root and its `home/` subdir, or trace which path the run actually reads (`_HERMES_HOME_OVERRIDE` contextvar, `named_profile_home()` in `hermes_constants.py`) before assuming the symlinks landed where the plugin looks.

**Verifying dispatch when a queued call doesn't ring.** Placed calls append a timestamp to the `history` array in `conduit-calls.json` (the profile home serving the session). After a tool returns `ok: true` / `call_at_turn_end`, a missing new history entry means the tool ran and wrote the queue but the turn-end dispatch hook never fired — the plugin state or the phone were not the problem, and the run's clean logs do not prove delivery. Webhook-platform sessions were observed hitting exactly this: the tool executes, the agent run reports success, and the ledger stays unchanged, so treat call delivery on webhook sessions as unverified until a history timestamp appears; diagnose the missing dispatch rather than re-checking the symlinks.

## Why a plugin tool silently disappears from the catalog

Availability is gated by the plugin's `check_fn` at tool-list build time; a failing check removes the tool from the model's catalog with NO error, so the model reports "No tool named X exists" even though the plugin loaded fine. The tool being absent is diagnosis, not a code bug.

Conduit's `conduit_call_user` check requires BOTH: `client.load_state()` non-null (a `conduit-push.json` containing a `credential`) AND `calls.settings()` with `enabled` true and (`when_asked` or `decides`) true. `conduit-calls.json` DEFAULTS to `enabled: False` — a missing or unreadable calls file hides the call tool even when pairing is healthy.

**Diagnose with the log, not the model's complaint:** search the agent log for `check_fn` (`search_files` pattern `check_fn`, path `<profile-home>/logs/agent.log`) — it prints one line per tool hidden by its availability check (`check_fn available returned False; dependent tools will be unavailable this turn` — several conduit tools share the name `available`, so correlate lines by timestamp with the run). If a run shows NO `check_fn` line for the missing tool while sibling tools from the same plugin ARE visible, the failing tool's check is the culprit but was not logged — verify its exact chain in the plugin source (`call_tool.py` for conduit), and check the platform-toolsets grant as the other gate (see hermes-gateway-operations: Webhook platform).

## Side-effecting plugin gate

Before activating a plugin action that can delete, modify, send, schedule, or call external services:

1. Identify every path, service, and object the action can touch from authoritative documentation **and the installed implementation** when available.
2. Verify that the implementation's scope exclusions meet the user's boundary. A generic claim such as "under `HERMES_HOME`" is insufficient when that home contains nested profiles, checkouts, caches, workspaces, or other protected subtrees.
3. Use a non-destructive status/preview where supported, but inspect what the preview does *not* cover. Do not assume a file-only dry run accounts for directory sweeps or lifecycle hooks.
4. If the implementation cannot demonstrate compliance with the stated scope, stop before the destructive action and report the precise incompatibility. User approval for a plugin's named “safe” mode does not override an explicit no-touch boundary.
5. Capture before-state evidence (plugin enablement, audit/tracking state, relevant filesystem/disk metric) immediately before the state change.

## Executing a bounded plugin action

1. Start only the interface that is proven to dispatch the plugin command. If using a chat/slash command, first validate dispatch with a read-only plugin command such as `status`.
2. Invoke the approved mutating action exactly once.
3. Wait for the plugin's documented completion signal or audit summary; a typed-command echo or return to a prompt is not evidence of completion.
4. If audit evidence reveals scope escape or the completion marker never arrives, terminate the operation where safe, make no compensating changes outside approval, and classify the result as incomplete/revision-required.
5. A plugin left enabled after an interrupted run is an ongoing risk, but disabling it is still a separate state change: clearly surface the risk and obtain explicit user approval before disabling, reconfiguring, or rerunning it.
6. Re-read plugin status and its audit/state files; compare the before/after disk metric without attributing unrelated concurrent activity to cleanup.

## Reporting

Report separately:

- exact profile home and plugin source/version;
- requested state change and CLI verification;
- command/action count and its documented completion evidence;
- exact audit-log effects, including skipped/stale items;
- scope compliance or every violation;
- before/after measurements and known attribution limits;
- whether the plugin remains enabled and the safe next action.

Never claim a cleanup or plugin action completed when its completion/audit summary is absent.

## Reference

See `references/disk-cleanup-profile-boundary.md` for a confirmed disk-cleanup quick-mode boundary failure and the resulting preflight requirements.
