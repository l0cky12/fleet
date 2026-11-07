---
name: evidence-backed-hermes-audits
description: "Use when auditing a Hermes setup read-only before changes."
version: 1.0.0
author: Hermes Orchestrator
---

# Evidence-Backed Hermes Audits

## Use when

Use for a user-requested review of a Hermes Agent installation, profile topology, skills, memory, integrations, surfaces, scheduled jobs, configuration hygiene, or workflow improvements—especially when the user requires read-only discovery before approving individual changes.

## Principles

1. **Treat live local evidence as distinct from recall.** Current configuration, process state, jobs, channels, and logs must be discovered read-only. Persistent memory and session history are context only and may be stale. **Never trust a memory/claim that cleanup "already happened" — re-verify against the live disk before reporting or acting.** Memory and parallel sessions frequently assert prior work that was never actually applied; if they disagree, live evidence wins and it also protects the approval boundary (state plainly that nothing is applied yet — it's all pending the user's sign-off).
2. **Preserve the approval boundary.** Never change configuration, install/remove skills or plugins, create profiles, write memory, restart services, access secrets, or reveal secret values during discovery unless the user separately authorizes that exact action.
3. **Use official documentation first.** Treat current Hermes documentation as capability authority. Use source code only to validate implementation details absent from docs. Community/GitHub examples support patterns, not feature claims.
4. **Separate evidence labels.** Every substantive finding must be marked as one of:
   - **Confirmed in this setup** — direct read-only local evidence.
   - **Confirmed Hermes capability** — current official documentation or source evidence.
   - **Community-proven pattern** — reproducible public GitHub/community implementation.
   - **New but feasible suggestion** — a proposed improvement with an official-doc or source-backed implementation path.
   - **Assumption / unknown** — not verified; never turn into a recommendation without a validation path.

## Discovery DAG

Dispatch only non-overlapping tracks. Typical parallel tracks are:

1. **Local diagnostics:** installation/version, active profile, redacted configuration metadata, skills/plugins, toolsets and integrations, profile inventory, gateway/surface state, cron jobs, non-secret logs including `logs/process-results/*.json` (identity cross-check) and `logs/mcp-stderr.log` (MCP server startup evidence).
2. **Knowledge continuity:** read-only wiki and relevant session-history search for prior decisions, known constraints, and stale/conflicting records.
3. **Official and community research:** current Hermes docs followed by credible repository/community examples.
4. **Memory hygiene:** classify recalled/persistent data into durable preferences, durable environment facts, stale task history, assistant artifacts, sensitive data, and unknowns.
5. **Host resource contention:** when the user reports sluggishness or unreachability, check /proc/loadavg, /proc/meminfo, nproc, and gateway-starts.log for restart frequency. Identify co-running workloads (t3 coding agents, heavy cron jobs) sharing the same LXC/host. Use /proc files over shell utilities (ps/free may be absent in restricted LXC containers).
6. **Cron efficiency audit:** inspect cron/jobs.json for schedule frequency versus actual need — flag anything running every 1-15 minutes that does not require that cadence. Cross-check delivery.db or executions.db for failure rates to identify wasted compute.
7. **Skills prompt footprint:** report the size of .skills_prompt_snapshot.json (or equivalent skills-prompt assembly file), total skill count, and estimated character impact on context. This is a cross-cutting accuracy diagnostic — a bloated skills prompt degrades instruction following on smaller models and drives up per-session token costs regardless of model.

Do not send two agents to independently perform the same local audit. Add a report-rubric task only if it does not repeat research.

### Multi-profile audits

When the user asks to audit every profile on the box (profile topology), do NOT send one agent to inspect all of them sequentially — it hits rate limits, takes too long, and the single agent's context fills with the first profiles before reaching the last.

Instead, batch profiles into parallel subagent delegations. Rules:

- Divide profiles evenly across parallel subagents. Max 5 profiles per subagent (more than that and the subagent's own context gets too full to hold individual findings for each).
- Use `delegate_task` to dispatch one subagent per batch. Respect the runtime's max concurrent children (typically 3).
- Every batch subagent gets the same inspection scope (SOUL.md → config.yaml → skills count/mismatch → MCP path liveness → logs → model tiering) so results are comparable.
- Every batch subagent receives the same evidence-labeling requirement and the same known-systemic-issues list so they do not re-report cross-cutting findings as per-profile ones.
- The parent receives per-profile verdicts, aggregates cross-cutting patterns (skills sprawl, dead paths, model-mix imbalance), and reports the combined picture — never concatenate raw subagent output.
- The orchestrator profile itself is typically the most complex — audit it separately (single-profile anatomy audit) before or alongside the batch.

See `references/multi-profile-batch-audit.md` for the concrete template and contract.

## Single-profile anatomy audits

When the user wants to understand one profile, inspect `SOUL.md` first, then `profile.yaml`, `config.yaml`, every discovered `skills/**/SKILL.md`, `logs/process-results/*.json` (identity cross-check), `logs/mcp-stderr.log` (server startup evidence), current official docs, and only then narrow CLI evidence. Do not hardcode the skill list.

Set the evidence boundary before inspection. A command may be non-destructive yet still violate a strict audit by reading excluded databases or mutating a package cache. Do not use package runners such as `npx <package> --version` as availability probes. Distinguish `declared`, `configured`, `executable present`, `authenticated`, `reachable`, and `exercised`; leave any untested stage `UNVERIFIED`.

If a delegated auditor consults a prohibited source, reject the derived claims, re-gather allowed evidence, disclose the boundary failure, and never call the original run fully compliant. Check the returned report itself for every requested section, example count, path-and-line citation, official URL, and exact command before acceptance. See `references/profile-anatomy-audit.md` for the full workflow, status model, cross-checks, and report structure.

## Delegation contract

Every audit subtask needs objective, scoped inputs, measurable acceptance criteria, read-only constraints, allowed tools, prohibited actions, dependencies, risk level, approval status, max attempts, and evidence requirements.

Require the specialist response contract:

```text
task_id:
status: complete | blocked | needs-input | revision-required
summary:
deliverables:
evidence:
validation:
risks:
unresolved_items:
recommended_next_step:
```

### Contract validation gate

Before using a specialist result in a report, confirm all response-contract fields are present. If fields are missing, request one formatting-only revision; preserve the underlying conclusion but do not label it approved evidence until the revision arrives.

**Revision-context rule:** subagents run in isolated contexts and may not be able to recover their own prior output through session search. When requesting a formatting-only revision, pass the absolute path of the saved `subagent-summary-*.txt` artifact and state that it is the authoritative source to preserve. If the original result was supplied only inline, include the material findings again in the revision context. Do not accept a response that merely says findings were “preserved” without reproducing the required conclusions.

**Delayed-delivery recovery:** completed background tasks can remain visibly pending when their response lacks the required contract. If this happens, inspect the saved summary or (once only) its live transcript to determine whether the work actually completed, then issue a context-complete formatting revision rather than re-running the underlying audit.

## Memory audit rules

Keep only stable, high-signal, user-confirmed preferences and durable environment constraints. Consolidate overlapping preferences.

Exclude or flag for removal:
- dated task progress, completed work, ticket/task IDs, and one-off troubleshooting narratives;
- runtime facts such as current host, paths, versions, active profile, or authentication status;
- assistant self-representations, tool claims, promises, and prior-agent conclusions;
- personal or organization identifiers unless the user has explicitly confirmed their retention is useful;
- credentials, account identifiers, tokens, and sensitive operational values.

When a compact memory backend/profile card is empty but raw recall is noisy, recommend a proposed curated memory schema—not a memory write—until the user approves.

## Recommendation requirements

For each proposed change, include:

| Field | Requirement |
|---|---|
| Problem / opportunity | Specific observed friction or verified capability gap. |
| Relevance | Tie to the user's documented workflow or environment. |
| Evidence | Local evidence plus official/community citation as applicable. |
| Expected benefit | Concrete outcome; label estimates as estimates. |
| Risk and prerequisites | Include privacy, security, service-impact, or maintenance risks. |
| Exact path | Copy-pasteable implementation prompt or exact documented steps. |
| Approval | State whether explicit approval is required before action. |

Score and rank using impact, effort, risk, and personalization value. Do not recommend speculative features; every new-but-feasible recommendation needs a cited implementation path.

## Async delegation discipline

- Background research is not a completed result. Say it is pending; do not claim review or validation before evidence returns.
- Do not poll background delegation transcripts merely to wait. Continue with independent, non-duplicative work or return a concise pending status.
- When delayed results arrive, validate their contract and integrate only their verified findings.
- Never repeatedly dispatch duplicate research because an earlier job has not returned.

## Reference

- `references/memory-hygiene-evidence.md` — compact evidence categories, review questions, and a safe proposed schema for memory-hygiene findings.
- `references/audit-probes.md` — copy-pasteable read-only probes for a large multi-profile audit: skills-snapshot overhead, per-profile state.db usage, stale-profile detection in kanban, frozen-cron detection in executions.db, state-snapshot secret-exposure check, and duplicated-storage discovery. Includes the YAML-parse (not line-grep) pitfall and schema-drift caveats.
- `references/cost-optimization-audit.md` — the **cost** dimension: per-profile model usage as the top recurring-cost lever, dead-provider-key detection via model logs, CLI-agent skill sprawl (per-run billing), and skill-library duplication measurement. Use when the user asks to cut cost / simplify / prune. Never invent dollar figures — the auditor identifies drivers and hands the user a measurement plan.
- `references/cleanup-execution.md` — the APPROVED-change phase after an audit: proving which `hermes-agent` checkout is live vs a stale duplicate (launcher repoint), per-profile cron-store locations + frozen-cron handling, profile-removal dependency checks, and slimming a profile via `skills.disabled` (reversible) with name-validation. Plus this session's additions: **model re-tiering** (the `config.yaml` `model:` block — edit `config.yaml`, NOT `profile.yaml`, and move `default`+`provider` together so deepseek/openrouter models don't route through `openai-codex`; re-verify every file with `yaml.safe_load` because `lint:ok` doesn't catch semantic corruption), **`.env` credential-store handling via terminal** (file tools are denied; confirm a key is actually uncommented/active before flagging it), **SOUL.md routing-registry cleanup** (on-disk profile presence ≠ a SOUL.md bullet — check both), and **lifestyle-bundle pruning** (quarantine high-duplication bundles like `apple, smart-home, social-media, gaming, gifs, yuanbao` from specialist profiles vs keeping load-bearing `github, research, productivity, ...`). Use when the user approves removing/archiving artifacts.

## Relation to other phases
The audit is read-only (see `references/audit-probes.md`). Once the user explicitly approves
removals, switch to `references/cleanup-execution.md` for reversible removal, archiving, and
post-change verification. Never conflate "recommended removal" with "done" — the execution
phase has its own deps-, backup-, and rollback discipline.

## Delivery checklist

- [ ] Findings distinguish local confirmation, documented capability, community pattern, proposal, and assumption.
- [ ] No discovery action changed state or accessed/revealed secrets.
- [ ] Every recommendation identifies an exact approval gate.
- [ ] Official Hermes evidence takes precedence over memory and community claims.
- [ ] Memory recommendations distinguish curation proposals from actual writes.
- [ ] Include quick wins, personalization, reliability, power-user workflows, simplification, Top 5, this-week checklist, unanswered questions, and phased order when requested.
