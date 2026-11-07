---
name: specialist-response-delivery
description: "Use when reporting specialist work under a contract."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [delegation, reporting, verification, deliverables]
---

# Specialist Response Delivery

## Purpose

Use this skill when a user, orchestrator, or delegated-workflow contract requires a structured specialist response. Deliver the requested artifact exactly, ground claims in real evidence, and clearly separate completed work from proposed work.

## Required response contract

Unless the caller provides another schema, return these top-level fields in order:

1. `task_id`
2. `status`
3. `summary`
4. `deliverables`
5. `evidence`
6. `validation`
7. `risks`
8. `unresolved_items`
9. `recommended_next_step`

Use `complete` only when the requested deliverable has actually been produced and verified. Use `blocked` when a prerequisite prevents completion; name the missing prerequisite rather than guessing.

### Status-value discipline

When the caller supplies an exact status enum, use one allowed value **literally**. Do not substitute near-synonyms such as `completed`, `done`, or `success`. Before sending, validate that `status` exactly matches one of the caller's permitted values; an otherwise correct receipt with an invalid status requires correction before acceptance.

## Preserving a prior deliverable

When revising a prior answer while retaining a full prompt, script, configuration, or other artifact:

1. Retrieve the canonical prior artifact from the original conversation/source before drafting. Do not reconstruct it from a summary when the original is accessible.
2. Reproduce it in one clearly delimited, copy-pasteable block. Preserve every required portion; do not use ellipses, summaries, or references in place of substantive text.
3. Put a required correction or feasibility constraint inside the artifact if a future implementer must follow it. State whether the artifact is verbatim or revised and why.
4. Validate internal consistency: required tools, operating system, build method, security boundary, and approval gates must be technically feasible together.
5. Never imply repository edits, builds, deployments, commits, pushes, PRs, credential access, or infrastructure changes unless the current task performed them and evidence proves it.

## Evidence and validation

- Cite the canonical source for retained artifact text.
- For material technical claims, prefer official vendor/project documentation and give URLs in `evidence`.
- If the caller requires **exactly** the contract fields, do not append a separate top-level `Sources` section even if a citation workflow normally would. Put numbered citations and their URL/source mapping within the required `evidence` field, preserving schema compliance.
- Distinguish documentation validation from live-system testing.
- Record no-change verification separately when a task is documentation-only or read-only.
- Keep risks actionable and scope-specific; do not preserve transient tooling failures as permanent rules.

### Read-only infrastructure review

When reviewing Terraform or similar infrastructure code without changing infrastructure:

1. Run formatting, syntax/static validation, and safe secret detectors first. State exactly which checks are static rather than presenting them as deployment proof.
2. Treat a plan as a separate provider-connectivity validation. If a local dependency (such as a daemon socket) is unavailable, test one explicitly non-mutating variant when permitted (for Terraform, `plan -refresh=false` with variables chosen to avoid absent build artifacts). Record whether provider configuration still requires connectivity; do not claim this flag is an offline workaround without evidence.
3. Separate resource-schema confirmation from runtime XML/device confirmation. A provider schema can prove accepted HCL fields but does not prove generated infrastructure semantics such as a bootable optical device.
   - For XML/XSLT workarounds, inspect the exact pinned provider version's XML-generation path and evaluate every retained sibling element/attribute, especially disk target bus/device, controller requirements, source type, and boot order. An identity-style XSLT that changes one XML attribute can preserve an incompatible generated target and produce invalid runtime XML.
   - Confirm that the transform selector cannot affect unrelated resources. If live libvirt is unavailable, label source-level transformation reasoning as static evidence and require later `dumpxml` plus boot validation.
4. If the workspace changes externally during the review, name that in validation, ground findings in the last observed paths/outputs, and request a rerun after subsequent edits rather than claiming a stable final snapshot.
5. Treat a response-only validation as `complete` when its requested report and all available evidence have been delivered, even if an individual non-mutating check is blocked. Quote the exact blocker and make clear that it is not a successful runtime validation.
6. Before `terraform init` or a plan that could create ignored local cache/plan artifacts, confirm they are absent. If the task expressly permits cleanup, delete only artifacts generated by the check, prove their absence, then collect final `git status --short`.
7. Run Git status from the requested project directory and report it literally. If the directory is merely nested under an enclosing Git repository, explain that the output describes the enclosing repository rather than falsely declaring the project clean.
8. For required secret scans, report only boolean/count evidence; never print matched paths or values. If an authoritative required stale-path list was omitted, do not invent it—report the missing input and label any paths checked as candidates.
9. Before treating a missing static installation asset as a defect, search the complete intended configuration tree, including symlink-based enablement directories such as `*.wants/`. A service definition and its enablement link may be deliberately separate; cite both the link target and the unit's `[Install]` stanza before issuing a correction.
10. When a pinned provider natively infers device semantics from a file convention (for example, an ISO filename), remove unsafe XML/XSLT workarounds rather than transforming partially generated XML. Enforce the convention in Terraform with variable validation and an attachment-gated precondition; retain unrelated physical-volume formats. Describe provider behavior as static/source evidence only, and require a post-approval live inspection (for example, `dumpxml`) plus functional boot validation before claiming runtime semantics.
11. Scope absence claims precisely when dependencies are cached in-tree. For example, distinguish “no project XSLT configuration or stylesheet remains” from an absolute claim when a provider cache contains historical documentation mentioning XSLT. Record the search exclusions and separately verify the configuration has no relevant block or workaround.
12. For custom-image build manifests, hash every material regular file recursively under the tracked build profile—not just top-level configuration files—and record symlink path/target material separately, because ordinary checksum tools may follow links. Document exact coverage, explicitly distinguish an independent audit/download gate from a separate custom build when there is no mechanical input dependency, and make the static verifier test both manifest traversal and provenance claims.

## Read-only in-progress code checkpoint reviews

When reviewing an implementation that may still be changing:

1. Capture `git status --short` as the first repository command and retain it literally as the initial snapshot.
2. Inspect both tracked diffs and relevant untracked files. For required untracked deliverables, confirm their presence at both the initial and final status snapshots.
3. Re-capture `git status --short` at the end. If files changed during the review, identify the newly changed paths and return `status: blocked`; do not represent the source as a stable or complete implementation.
4. Do not run tests, builds, formatters, migrations, Docker, services, cleanup, commits, or integration calls when the checkpoint contract is read-only and restricts them.
5. In `evidence`, distinguish observed safeguards from unverified requirements. State specifically which required areas are missing or deferred (for example mutation instrumentation, UI, retention cleanup, or tests), rather than describing a partial feature as complete.
6. For security-sensitive audit features, check: actor attribution is derived from trusted `req.user`; authorization is enforced at the route mount as well as handler logic; role/filter visibility is tested; SQL values are parameterized; metadata and errors use an allowlist or robust value redaction; retention deletion is bounded; and no runtime migration/service side effect was introduced.
7. When a prior review identified test gaps, verify that the revised tests exercise the real production units rather than only helper functions: mock the audit writer to prove actor provenance, normalization, and query values; trigger mutation middleware through both 2xx and failure responses; enumerate every required router registration; mount the actual audit router with its authentication/role middleware to prove authorization, filters, cursor parameters, and DTO non-leakage; render both desktop and mobile navigation plus a direct-route guard for each role; and compare fresh-init SQL with the operator migration for every column, constraint, index, and idempotency clause.
8. `git diff` excludes untracked deliverables. Read every required untracked implementation and test file directly, then use initial and final `git status --short` snapshots to prove the review source remained stable. For a no-test review, state explicitly that coverage was inspected statically and do not report a fresh test pass.

## Submitted-material review deliverables

For high-risk, document-only personnel, eligibility, compliance, or credential reviews, preserve a strict evidence boundary:

1. Inventory the input directory first and distinguish applicant/source materials from governing rubrics or instructions. Report the actual material count; never manufacture records to match a stated count.
2. Give every material a stable neutral identifier derived from its source filename, and retain that mapping in the per-record analysis, summary, and CSV.
3. Treat the review as preliminary human decision support, not a hiring, rejection, suitability, background, or truthfulness determination. Score only directly stated job-related evidence.
4. Cite every awarded non-zero criterion, bonus, triage status, and material limitation using the requester’s required source format. For document citations, include identifier, filename, page/section, and an excerpt or faithful paraphrase.
5. If a required qualification is absent or ambiguous, use an evidence-gap / human-verification label rather than making a final adverse decision. Background-check outcomes and possible inaccuracies remain human-verification-only unless submitted material explicitly supplies the relevant result.
6. Do not use protected characteristics or proxies, including names, addresses, photographs, age or graduation-date inference, organizations as proxies, employment gaps, or document formatting as adverse evidence.
7. When a scoring rubric includes a base scale plus bonuses, calculate base, bonus, and total separately. Mechanically validate each CSV row’s component sum, total, unique ID count, and alignment with the narrative summary before delivery.
8. Treat every caller-specified record heading, table column, row, score-field label, human-review band string, and CSV header/order as mandatory. Do not compress fixed tables into prose, omit zero-score rows, substitute abbreviated labels, or rename required fields (for example, `Overall Score`).
9. Before approval, visually sample the generated artifact as well as running mechanical checks. Confirm each record has every requested section; rationale and citation are in their required separate columns; required closing fields such as strengths, missing/unclear evidence, verification flags, and review notes are present; and individual, summary, and CSV terminology matches exactly.
10. When citations containing literal pipes are placed in Markdown table cells, escape each pipe as `\\|`. Validate shape by splitting only on **unescaped** pipes. Before any bulk table transformation, retain an immutable source copy or structured parse and test one record first—naïve `split('|')` parsing silently truncates citations and can discard evidence.

## Feasibility gates

Check for incompatible requirements such as a distribution-specific build tool used to produce another distribution's artifact. Require a supported build chain, unattended invocation, pinned inputs, and an explicit reproducibility definition.

For Kali ISO builds initiated from Arch, see `references/arch-hosted-kali-iso-build.md`.

## Deliverable persistence

A large deliverable that exists only in the final assistant message may be
inaccessible after the session store is pruned, even when `kanban_complete` was
called. The kanban result field and `summary` have hard size limits; exceeding
them silently truncates the deliverable.

**Rules:**

1. When the deliverable exceeds or approaches ~5KB (too long for a kanban
   summary), write it to a persistent accessible path and include the absolute
   path in `evidence` or pass it via `kanban_complete(artifacts=[path])`.
2. When the deliverable's value is the *content itself* (report, spec, analysis),
   do NOT rely solely on embedding it in the assistant message. Use the
   write-tools available in your profile (write_file, terminal heredoc) to place
   a durable copy.
3. If you have no write tools (read-only profile), state that limitation
   explicitly in your response: the deliverable exists only in-session, and
   the orchestrator should recover it from the session store before the
   session is archived. Do not substitute `skill_manage(write_file)` for the
   missing tool and then report the deliverable as written: it lands under the
   profile's own `skills/` tree, where the caller will not look, and a real
   deliverable reads as a false delivery claim. A named output path is the
   deliverable; anything else is a loss.
4. For kanban workers: pass your final deliverable as `kanban_complete(artifacts=...)`
   when the tool is available, not just in `summary`. The artifacts undergo
   scratch-to-durable copy before the task closes.

## Common pitfalls

- Omitting the full requested artifact because a summary appears sufficient.
- Calling a procedure reproducible when package feeds, base images, build timestamps, or source revisions remain unpinned.
- Claiming bit-for-bit reproducibility without a repeated-build checksum comparison.
- Treating a host OS's native ISO tool as a generic ISO remastering tool.
- Mixing planned actions with completed actions.
- Reporting successful validation when only a document review occurred.
- **Embedding a large deliverable only in the final assistant message without persisting it to disk.** The kanban_complete result field and summary have hard size limits; the session store may be pruned. Write to an accessible path or explicitly note the limitation.
- **Reporting a file deliverable as written when the write actually went to the profile's own skills tree via `skill_manage`.** The caller verifies the contract path and `kanban_attachments`, finds neither, and rejects a complete deliverable. When accepting as the caller, check both before believing a completion summary; the recovery procedure lives in the `hermes-orchestrator-dispatch` skill.

## Configuration-change evidence

For approved configuration migrations, separate **semantic** and **textual** verification:

1. Capture the relevant values with the product CLI before and after the write; use profile-scoped CLI setters rather than hand-editing configuration files.
2. Compare parsed configuration snapshots and allow only the explicitly approved keys.
3. Also inspect a raw textual diff. Some CLI serializers can discard comments, whitespace, or commented-out examples while preserving parsed settings.
4. Report any textual side effect explicitly. Do not characterize a comment-only change as a setting change, and do not restore it through a prohibited raw-file edit just to hide the side effect.

## Orchestrator handoff and in-progress delivery

When an orchestration task is still running in the background:

1. Treat dispatch as a state transition, not proof of active progress or completion; make subsequent factual claims only from the specialist response and its evidence.
2. Do not repeatedly send provisional status messages as final delivery. Report only material state changes: dispatched, result received, revision requested, approved, or blocked.
3. Do not poll background specialists merely to fill a turn. Queue a dependent review only after its prerequisite specialist response arrives. Repeated `sleep`+`tail` on the live transcript is the same poll — it re-sends the whole conversation each time and burns tokens. After the single allowed heartbeat (see §7), stop and wait: the async result re-enters on its own, and the completion event is the only authoritative signal.
4. If the user repeats an unchanged standing goal, preserve the existing delegation and do not create duplicate tasks. Treat an automated continuation cue as a reminder of the standing goal, not authorization to bypass declared dependencies or start overlapping work.
5. Do not answer repeated continuation cues with final-style "waiting" summaries. Report only a material transition (result received, revision dispatched, approved, or blocked), unless the user asks a genuinely new question.
6. A quiet live transcript is not a stall determination. Treat the asynchronous completion event as authoritative; only classify a delivery as failed when the scheduler returns an explicit failure. If it reports session-storage persistence failure, make a read-only prerequisite check and retry once with a shorter self-contained contract, rather than duplicating work.
7. After a material delay, one read-only live-transcript heartbeat check is permissible to distinguish real progress from a potential stall. Treat it only as interim evidence, not completion proof. If it shows a failed targeted edit with an explicit no-change result, preserve the same owner and let it retry with narrower context; do not start an overlapping implementation.

## Truncated async result recovery (completed ≠ delivered)

When an async delegation returns `status=completed` but the body is only the
agent's last "thinking" line — no actual deliverable — that is a truncated
self-report, not a finished artifact. Verify before accepting or discarding:

1. **Read the live transcript before re-running.** The throttled run's verified
   findings are already recorded in the delegation live log
   (`~/.hermes/profiles/<profile>/cache/delegation/live/<delegation-id>/task-0.log`).
   Extract the candidates it surfaced; treat them as pre-verified seeds.
2. **Re-dispatch a seeded completion run with a hard tool-call budget** (e.g.
   "<=6-8 calls; do NOT re-sweep the seeds; one curl of the raw README / repo
   contents when needed") rather than re-running from scratch — the user pays per
   token. This is the difference between a 590s/14-call near-duplicate run and a
   ~188s/3-call run.
3. **An empty or heavily-excluded recommended set is a legitimate, cost-correct
   outcome.** Do not let the re-run widen scope to pad the bundle. If a sought
   item cannot be verified within budget, report it as an honest gap in the
   deliverable's excluded section — never a fabricated URL.

## Revision-state verification for repository handoffs

When a delegated revision asks whether corrections were **actually committed**, treat the response as an evidence receipt rather than relying on a prior specialist claim:

1. From the actual repository root, capture the exact branch, `HEAD` SHA, and `HEAD` parent SHA(s). If the caller supplied a reviewed SHA, capture that commit's parent(s), list commits in `reviewed..HEAD`, and list paths changed in that same range.
2. Inspect the correction commit's path list and diff sufficiently to map every caller-required correction to committed code or documentation. State `blocked`/`revision-required` if any required correction is absent; never infer it from a commit subject alone.
3. Run the requested safe validation against the committed worktree, and reproduce every individual PASS/RED-GREEN record rather than only reporting an aggregate pass. Label static checks and mock/local tests accurately.
4. Capture `git status --short` last. If an unrelated path must remain untouched, report both its range diff (to prove it is absent from the scoped commit) and its current status (to distinguish uncommitted local work from committed scope).
5. Preserve an exact top-level response contract. Put branch/SHA/parents/changed paths/status, secret-scan count-only evidence, and no-change facts inside `evidence` or `validation`; do not append non-schema fields when exact contract fields were requested.

If the nominal workspace is not itself a Git repository, discover the repository before reporting. A linked worktree can have stale metadata; verify the canonical repository root independently and clearly identify which root supplied the Git evidence.

## Commit-and-push WIP under a build/test gate

When a delegation says "commit and push the uncommitted WIP" and makes `npm run build` exit 0 AND `npm run test` pass a **hard precondition**:

1. Treat the gate as blocking. Run build and the full test suite first and capture their exact output tails as evidence (`echo "EXIT=${PIPESTATUS[0]}"` after each). Record HEAD/SHA before anything else so you can prove no change was made.
2. If `build` or `test` exits non-zero, do **not** stage/commit/push. A failing WIP pushed to `master` violates the contract. Return `status: blocked`, name the gate that failed, and enumerate the specific failing test files/errors with counts (e.g. `23 failed | 153 passed`, which files). Do not guess-fix a large feature set the caller didn't specify — a few hundred lines of invented app logic is fabrication, not completion.
3. Distinguish *code-completeness* gaps (missing exports/functions the tests reference) from *environment* gaps (missing `.env`, DB, local tooling). Verify statically which category each failure belongs to before reporting.
4. Verify the remote is even reachable before promising a push: `git ls-remote origin master` can fail with `Could not resolve hostname <alias>` when the SSH host alias isn't in `~/.ssh/config`. That is a separate blocker to report, not a substitute for the build/test gate.
5. Exclude non-app files (`.claude/`, generated reports, `.env*`) from any add. Only commit files the deployed app needs.
6. Keep the working tree byte-identical if you abort; verify with `git status` you changed nothing.

See `references/git-commit-gate-and-broken-npm.md` for the concrete invocation recipe.

## Scoped service-recovery delivery

For a narrowly authorized production service recovery, report the replacement and preservation boundary explicitly:

1. Capture and report the failed and replacement service container identities, plus the replacement's state, restart count, and a short stability observation.
2. For protected dependencies such as a database, capture identity and health before and after. State that the ID, start time, and restart count are unchanged when that is the evidence.
3. State the exact deployment scope (for example, Compose `--no-deps` for one service) and affirm that no migrations, rollback, volume removal, or unrelated-service actions occurred when prohibited.
4. Validate externally observable behavior using status codes only where the contract prohibits response bodies, cookies, tokens, or secrets. Record the status and its expected authorization meaning rather than printing content.
5. Distinguish a host port publication from the in-container application process: report both the Docker binding and the intended process command when available.
6. If the replacement fails, stop after collecting a sanitized startup error. Do not roll back, delete, or widen scope unless separately authorized.

## High-risk adapter implementation receipts

For a feature that adds a live-capable adapter while live execution is prohibited:

1. Keep the adapter injectable (`*_BIN`, endpoint/client seam, or equivalent) and validate it only with fakes that record invocations.
2. For a destructive live apply guarded by dry-run confirmation, require a protected, expiring canonical plan artifact—not a re-computed hash alone. Bind the artifact hash to normalized inputs/configuration and preflight state; on apply verify artifact path, restrictive permissions, hash integrity, expiry, and fresh-state equality before mutations. Add fake-only regressions for expiry, tamper, and state divergence.
3. Capture every adapter's stdout/stderr. Emit only bounded diagnostics after redacting supplied secret values plus Authorization/Bearer headers, password values, and request URLs; tests must assert sentinel strings never reach stderr or persisted artifacts.
4. In addition to the normal suite, run one bounded ad-hoc fake-adapter probe that asserts dry-run/read paths contain no mutation grammar (for example `DELETE` or update commands) and that a sentinel token is absent from generated artifacts. Clean up temporary probes afterwards.
5. Do not report production grammar, authorization, or endpoint semantics as verified when the actual production CLI/client is unavailable; list that as an unresolved operational gate.
6. If requested acceptance coverage has not been added (for example fake live-apply sequencing), use `partial`/`revision-required` rather than `complete`, even when the pre-existing mock suite passes.
7. For adapter-error redaction, inspect exact production command grammar as well as sanitizer regexes. A test for `password=value` does not prove a positional production form such as `password value` is safe. Keep the currently generated secret available only to the sanitizer for the duration of its command, redact both known secret values and grammar-shaped values, and have fakes echo each actual secret-bearing argument shape. Assert sentinels are absent from command stdout, stderr, reports, machine reports, manifests, and confirmation plans.
8. Immediately before an irreversible cross-system step, require semantic—not merely parse-successful—postconditions. Verify every promised identity attribute (for example suspended state, the exact configured organizational-unit path, generated primary address, and retained original alias), and test each individual wrong-but-parseable attribute plus one full-match fake that permits the irreversible call.
9. If a final semantic postcondition fails after earlier cross-system mutations, do not attempt the irreversible downstream operation. Return nonzero and persist a sanitized, explicit partial/manual-review status so operators can distinguish it from a preflight failure.

## Completion checklist

- [ ] All contract fields are present and ordered.
- [ ] The requested artifact is complete and copy-pasteable.
- [ ] Completed versus proposed work is unambiguous.
- [ ] Material claims have evidence.
- [ ] Technical requirements are mutually feasible.
- [ ] Limitations and unresolved inputs are explicit.
- [ ] No unperformed side effects are claimed.
