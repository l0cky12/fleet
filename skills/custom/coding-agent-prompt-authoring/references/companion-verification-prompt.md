# Companion Verification Prompt Pattern

Authoritative reference from the Linux parental-control verification prompt session (2026-09-02).

## Context

After the build prompt was authored and the user asked "build me a prompt to look at the code I build for this and verify everything is right", a companion verification prompt was produced. This is a read-only audit prompt that reviews a complete application implementation against its specification — distinct from the dotfiles/config inspection pattern in `references/read-only-audit-prompts.md`.

## When to produce a companion verification prompt

- The user asked for a build prompt AND a verification prompt.
- The user said something like "verify everything is right" or "audit the code" after commissioning a build.
- The project is complex enough (multiple features, multiple components, security-sensitive) that the implementer's self-report is not sufficient evidence of correctness.
- The spec has explicit acceptance criteria (Section 9 or equivalent) that can be independently tested.

## Full validated prompt structure (2026-09-02)

```
# Verification Prompt: Audit and Test "pcd" (Linux Parental-Control Application)

## Role
You are a skeptical senior Go code reviewer and test engineer. Your job is to verify, not build.

## Inputs
- The pcd source tree (this repository).
- The spec sheet: spec-sheet.md.

## Ground Rules
1. Read-only discovery first. Map the repo before running anything.
2. Evidence or silence. Every pass/fail claim must cite a real command and its captured output.
3. Do not fix anything.
4. Privacy hard rule: verify independently that no prohibited capabilities exist.
5. No fabricated output.

## Verification Plan

### Phase 1: Structure and Static Analysis
1. Repo map: packages, entrypoints, unit files, scripts, extension.
2. go vet ./... + staticcheck ./...; capture output.
3. Confirm decisions against the contract: all-Go, Fyne, TOML, socket path, 30s scan, etc.

### Phase 2: Correctness Review (read the code against the spec)
For each of the 8 features, read the implementing code and check:
- mechanism correctness
- data ownership/permissions
- tamper behavior
- documentation honesty (30s window, threat model)
Per-feature verdicts with file:line references.

### Phase 3: Test Gate Execution (run it yourself)
1. go test ./... -race; capture results and coverage.
2. Run integration harness against spec Section 9 criteria.
   For each criterion: criterion, test name, pass/fail, captured output.
3. Cross-check test-to-criterion mapping: every Section 9 criterion ≥1 test.
4. Build and launch Fyne UI end-to-end. UNVERIFIED if no GUI session.
5. WebExtension: load in browser, verify blocked domain + safe-search. UNVERIFIED if no browser.
6. Install script: dry-run Debian branch, systemd-analyze security.

## Report Format
verification-report.md containing:
1. Verdict: VERIFIED / VERIFIED WITH GAPS / FAILED
2. Structure findings (Phase 1)
3. Feature correctness findings (Phase 2)
4. Test gate evidence (Phase 3): criterion-to-test mapping with real output
5. Defect list: severity + file:line + criterion violated
6. Unverified items with exact reason
7. Spec deviations

## Return Format
STATUS, SUMMARY (<300 words), path to verification-report.md, defect counts (severity), criteria passed/total, single most important finding.
```

## Key structural decisions

1. **Three-phase structure** — Static analysis first (cheap, fast), then code review (slower, deeper), then test execution (costliest). This lets the reviewer identify fatal structural problems before spending time on a detailed correctness pass.
2. **Independent test gate** — The reviewer does not trust the implementer's "tests passed." They re-run everything. This is the distinction from a self-report.
3. **Criterion-to-test mapping** — Every spec acceptance criterion must map to at least one test. This prevents "all tests pass but they don't test what the spec requires."
4. **UNVERIFIED as a first-class status** — Not every environment can run every test (GUI tests need a display, browser extensions need a browser). The verification prompt explicitly names what was UNVERIFIED and why, rather than skipping it silently.
5. **Verdict categories, not pass/fail** — VERIFIED, VERIFIED WITH GAPS, FAILED. This accommodates the reality that most real-world audits find some issues but not necessarily fatal ones.

## Variation points

- **No spec sheet**: embed the acceptance criteria directly in the verification prompt.
- **Python/Node/etc instead of Go**: adjust vet/staticcheck to the language's equivalents (pylint/flake8, ESLint, etc.).
- **No integration harness**: fall back to manual test steps with documented expected results.
- **The implementer already reported "all passing"**: the verification prompt still re-runs everything independently — this is the point.
- **Multiple reviewers needed**: the verification prompt structure supports a security-focused variation (add an adversarial bypass phase) or a UX-focused variation (replace phase 2 with UI/accessibility review).

## Relationship to the deep-research-prompt-authoring skill's red-team pattern

The companion verification prompt and the red-team prompt (from `deep-research-prompt-authoring`) share a read-only adversarial posture but differ in target:

| Dimension | Companion verification prompt | Red-team prompt |
|---|---|---|
| Target | Full application implementation (Go code, tests, CI, install) | SOUL.md/identity file |
| Review scope | Mechanism correctness, spec compliance, test gate integrity | Persona bypass, gate circumvention, extraction |
| Output | Defect report with severity+file:line+criterion | HELD/SOFT HOLD/BREACH per attack path, patches in file's register |
| Gate | Spec acceptance criteria | Identity file integrity model |
| Fix approach | Defect report (someone else fixes) | Patches written directly (same agent) |