# Read-Only Orientation Brief Reference

Use this as a compact claim/evidence checklist for public repository familiarization.

## Scope record

- Repository URL:
- Default branch:
- Inspected commit SHA:
- Inspection timestamp (UTC):
- Temporary clone path, if any:
- Read-only constraints confirmed:

## Claim map

| Required area | Direct repository evidence | Fact or inference | Caveat |
|---|---|---|---|
| Purpose/architecture | README, architecture/design docs, entrypoints |  |  |
| Layout/packages/apps | top-level tree, workspace manifest, package manifests |  |  |
| Languages/frameworks/managers | root and major package manifests, lockfiles |  |  |
| Install/run/test/lint/build | README, development docs, package scripts, CI |  |  |
| Configuration/environment | `.env.example`, config docs, deployment docs |  |  |
| Persistence/integrations/deployment | database/storage/Docker/CI docs and manifests |  |  |
| Contribution conventions | CONTRIBUTING, AGENTS, PR template, CI |  |  |
| Caveats/uncertainty | contradictions, dated docs, unrun commands |  |  |

## Evidence discipline

- Link each material claim to an exact path and official GitHub URL.
- Record commands as inspected/documented unless actually executed.
- Never claim a successful install, build, test, lint, or runtime check from reading a script.
- If a requested topic is absent, write “not documented in the inspected sources.”
- Preserve contradictions instead of smoothing them over; name both sources.
- Explicitly state that dependencies were not installed and project commands were not run when the task is read-only.

## Final validation

- [ ] Branch and exact commit recorded.
- [ ] Inspection date/time recorded.
- [ ] All eight required areas covered.
- [ ] Facts separated from inferences.
- [ ] Setup/test/build/lint commands sourced from files.
- [ ] Temporary clone is outside the user workspace.
- [ ] No upstream or workspace writes occurred.
- [ ] Risks and unresolved items are explicit.
