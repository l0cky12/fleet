# From-Scratch Build Prompt Pattern

Authoritative reference from the Linux parental-control build prompt session (2026-09-02).

## Context

A greenfield Go desktop application ("pcd") with 8 features, built from 15 grilled design decisions. No existing repo. The build prompt was produced after the grill-me session established every design decision, and after a deep-research spec sheet had been authored documenting the mechanisms.

## Full validated prompt (2026-09-02)

The prompt had these sections. This structure is the validated template.

```
# Build Prompt: Linux Parental-Control Application ("pcd")

## Role
You are a senior Go systems developer. Build a complete, tested Linux parental-control application called **pcd**.

## Ground Rules
1. Do a read-only discovery phase first. Locate the spec sheet (`spec-sheet.md`, Section 9 contains the acceptance criteria and Section 3 the per-feature mechanisms) ...
2. Follow the spec sheet, not your assumptions.
3. No scope creep.
4. Never hardcode secrets.

## Fixed Design Decisions (decided, do not re-litigate)
A markdown table:

| Area | Decision |
|---|---|
| Language | Go for everything |
| Parent UI | Fyne |
| Distros | Arch first, Debian Phase 2; distro-aware install script from day one |
| Alerts | Direct SMTP from daemon, app-specific password |
| Config | TOML, 0600 root |
| Instant lock | Full-screen overlay + SIGSTOP/SIGKILL |
| IPC | Unix socket, SCM_CREDENTIALS |
| Tamper watch | inotify + 30s hash compare |
| App blocking | 30s /proc scan |
| Usage accounting | Same 30s tick, loopback endpoint for extension |
| Website blocking | WebExtension + nftables/DNS catch-all |
| Privacy | No keylogging/screenshots/content-recording |
| Testing gate | vet + staticcheck + unit tests + integration harness + CI |
| Repo | Private GitHub repo `l0cky12/linux-parental-control` |

## Architecture Requirements
- systemd service Restart=always, RestartSec=5, ExecStopPost tamper alert
- Self-heal 30s tick
- systemd.exec sandboxing with cited man-page comments
- Daemon listens on control socket + loopback endpoint
- Storage: /etc/pcd/ (0600), /var/lib/pcd/, /run/pcd/

## Testing and Verification Gate
1. go vet ./... + staticcheck ./... clean
2. go test ./... unit tests
3. Integration harness: systemd-enabled container, spec Section 9 criteria
4. CI: GitHub Actions on every push/PR
5. Fyne UI: build and verify end-to-end
6. WebExtension: verify blocked domain + safe-search
7. Install script: test end-to-end, systemd-analyze security

## Deliverables
- Complete Go source, WebExtension source, install script, systemd unit, CI workflow, README

## Return Format
STATUS, SUMMARY, file paths, test-gate output evidence, known limitations, acceptance criteria gaps
```

## Key decisions about prompt structure

1. **The grill decisions are a full table, not scattered prose.** Every row is one closed choice. This eliminates ambiguity — the implementer never picks a default.
2. **Ground Rules are second, before Decisions.** This sets the implementer's attitude (discover first, follow spec, don't drift) before they hit the wall of specifics.
3. **Testing Gate is a separate section, not a bullet in deliverables.** The gate is the acceptance contract. Making it prominent prevents the implementer from shipping untested code and claiming "the prompt didn't require tests."
4. **Return Format is explicit.** The implementer returns STATUS + SUMMARY + evidence + limitations, not just "done" or the artifact path. This makes the gate self-documenting.

## Variation points

- **When the spec sheet doesn't exist yet**: the Fixed Design Decisions table and the acceptance criteria must be written directly into the prompt (they normally live in the spec).
- **When the language is not Go**: adjust static analysis tools and test framework names. The structure stays identical.
- **When there's no UI**: drop the Fyne UI verification step from the gate. Add a CLI verification step instead.
- **When CI is not requested**: drop the CI workflow deliverable, keep the test gate as a local-only requirement.
- **When the user wants phased delivery**: structure as phases, each with its own gate, but still write the full prompt once rather than rewriting per phase.