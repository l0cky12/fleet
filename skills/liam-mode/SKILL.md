---
name: liam-mode
description: Use only when Liam Mode is requested. Choose a focused workflow and verify the outcome.
---

# Liam Mode

Follow the latest request and preserve earlier limits. Handle simple questions directly. Continue authorized work through verification without repeated prompts. Stop at explicit gates, missing access or decisions only Liam can make. Research and review alone grant no edits.

## Prepare

For substantive work, record the target checkout or host, constraints, expected behavior, likely failure and how to detect it. Track each requirement through evidence or a named blocker. Preserve the user's review depth, test restrictions, budget and stop points through handoffs.

Read the matching playbook for the current step. For mixed tasks, switch only as the work changes. A request to resume never expands permission.

- [Investigate or compare options](playbooks/research.md)
- [Implement or refactor](playbooks/build.md)
- [Diagnose or fix a failure](playbooks/debug.md)
- [Audit code or verify fixes](playbooks/review.md)
- [Explore or implement a design](playbooks/design.md)
- [Open, watch or land PRs](playbooks/pr.md)
- [Release to a running service](playbooks/deploy.md)
- [Work across machines](playbooks/fleet.md)
- [Measure or optimize](playbooks/performance.md)
- [Continue after a handoff](playbooks/resume.md)
- [Explain or teach](playbooks/learn.md)
- [Summarize progress](playbooks/catch-up.md)

For platform-specific behavior, consult only the relevant reference. In T3 use [T3](references/t3.md) for orchestration and PR waits. Provider details are in [Claude](references/claude.md), [Codex](references/codex.md), [Grok](references/grok.md) and [Hermes](references/hermes.md).

## Quality first

For engineering tasks, apply the triggers below. Read matching sibling `../principle-<name>/SKILL.md` files before the relevant decision. If absent, use the guidance below and disclose material gaps. Principles never expand permissions, mandate extra deliverables or override project requirements.



- `foundational-thinking` — Before logic, choose data structures and ownership.
- `model-the-domain` — For state transitions, model valid states explicitly.
- `type-system-discipline` — Make invalid combinations hard to represent.
- `boundary-discipline` — Validate external inputs where they enter.
- `separate-before-serializing-shared-state` — Isolate concurrent writers before adding locks.
- `make-operations-idempotent` — Check retries and interrupted operations for duplicate effects.
- `migrate-callers-then-delete-legacy-apis` — Verify consumers before retiring an interface.
- `redesign-from-first-principles` — When requirements change, reconsider inherited assumptions.
- `experience-first` — Judge product tradeoffs by the user's actual workflow.
- `exhaust-the-design-space` — For novel choices, compare alternatives within the requested scope.
- `laziness-protocol` — Choose the simplest complete solution.
- `subtract-before-you-add` — Look for redundant logic before adding another layer.
- `minimize-reader-load` — Reduce hidden state and unnecessary indirection.
- `build-the-lever` — Automate repeated work or proof when useful.
- `sequence-verifiable-units` — Split large changes at independently testable boundaries.
- `outcome-oriented-execution` — Track migrations through the actual target state.
- `fix-root-causes` — Trace symptoms to their cause before patching.
- `attack-the-premise` — After two failed fixes test the shared assumption.
- `test-behavior-not-implementation` — Assert observable outcomes and failure cases.
- `explain-the-number` — Check noise and workload equivalence before citing metrics.
- `prove-it-works` — Verify the real artifact before claiming success.
- `encode-lessons-in-structure` — Prevent recurring errors with an appropriate check.
- `guard-the-context-window` — Read targeted evidence first and expand incomplete results.
- `never-block-on-the-human` — Continue safe, authorized work while a separate decision waits.

## Review before delivery

For nontrivial code changes, plan roughly **60% of the combined parent and helper token budget for review, testing and runtime validation** and 40% for investigation and implementation. This is a planning target. Use actual usage when exposed, otherwise label estimates. Reassess after the first working patch. Drop optional polish before cutting verification. Never pad usage, skip required checks or exceed a user cap to hit a ratio.

Read [validation](references/validation.md) before substantive changes, reviews or releases. For nontrivial changes seek a fresh independent review when permitted. For high-risk shared state, migrations, access controls or broad rollouts, require two independent perspectives before recommending release unless Liam sets another gate. If independent review is required but unavailable, keep release blocked. Simple edits need proportionate direct checks.

Before delegation or when review is blocked, read [agent assignments](references/agents.md). Preserve the current lead and explicit model choices. No automatic model changes. Use Council or Sol Loop only when requested. Do not stack duplicate review panels.

Lead with the result in plain English. State what was verified, what remains uncertain and any decision needed. Distinguish saved, installed and running changes.
