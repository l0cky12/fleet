# Skills catalog

Each folder here is one skill, copied from [mattpocock/skills](https://github.com/mattpocock/skills) or [michael-denyer/pstack-claude](https://github.com/michael-denyer/pstack-claude), except `council`, which comes from [fhlkfds/ai-skills](https://github.com/fhlkfds/ai-skills/tree/main/skills/council) (adapted from Theo Browne's [tstack](https://github.com/t3dotgg/tstack)) and adds Grok as a third member, and `sol-loop`, also from [fhlkfds/ai-skills](https://github.com/fhlkfds/ai-skills/tree/main/skills/sol-loop), except `no-slop-ui`, which is written in-house. All are MIT; each skill folder carries its license.

- `manifest.json` is the machine-readable list that `scripts/install-skills.py` reads.

## Skills (56)

| Skill | Source | Category | What it does |
|---|---|---|---|
| [`ask-matt`](ask-matt/SKILL.md) | mattpocock-skills | engineering | Ask which skill or flow fits your situation. A router over the skills in this repo. |
| [`grill-with-docs`](grill-with-docs/SKILL.md) | mattpocock-skills | engineering | A relentless interview to sharpen a plan or design, which also creates docs (ADR's and glossary) as we go. |
| [`retro`](retro/SKILL.md) | mattpocock-skills | engineering | Conduct a retrospective on a coding session. |
| [`grill-me`](grill-me/SKILL.md) | mattpocock-skills | productivity | A relentless interview to sharpen a plan or design. |
| [`grilling`](grilling/SKILL.md) | mattpocock-skills | productivity | Grill the user relentlessly about a plan, decision, or idea. Use when the user wants to stress-test their thinking, or uses any 'grill' t... |
| [`handoff`](handoff/SKILL.md) | mattpocock-skills | productivity | Compact the current conversation into a handoff document for another agent to pick up. |
| [`poteto-mode`](poteto-mode/SKILL.md) | pstack |  | poteto's agent style for concise, detailed responses, deliberate subagents, unslopped prose, simple code, and verified work. Use for pote... |
| [`create-verification-skill`](create-verification-skill/SKILL.md) | pstack |  | Generate a project-local verification skill that drives your app the way a user does — any language, framework, or platform. Use for /cre... |
| [`maintain-verification-skill`](maintain-verification-skill/SKILL.md) | pstack |  | Periodic pass that keeps a project's verification skill and feature map honest: parallel source readers per feature, one live session dri... |
| [`bro`](bro/SKILL.md) | pstack |  | Restate the last message in plain human language, with no jargon. Use for /bro or when asked to say it plainly. |
| [`correct`](correct/SKILL.md) | pstack |  | Find the mistakes agents keep repeating in this repo and make each one impossible. Try architecture first, then types, then a lint whose ... |
| [`no-comments`](no-comments/SKILL.md) | pstack |  | Spawn the comment-sicko subagent, fix accepted findings, and offer encodings for claimed constraints. |
| [`deslop`](deslop/SKILL.md) | pstack |  | Remove AI-generated code slop and clean up code style |
| [`blast-radius`](blast-radius/SKILL.md) | pstack |  | Find what a change could break somewhere else before it ships, beyond the diff, and prove the one fact it's safe because of by running re... |
| [`swarm`](swarm/SKILL.md) | pstack |  | Fan out N parallel workers, drain them, and return one report. Use for /swarm, 'swarm this', or parallel coverage, races, gauntlets, and ... |
| [`figure-it-out`](figure-it-out/SKILL.md) | pstack |  | Design an auditable playbook when no narrower one fits: a large migration, an ambitious multi-part change, or work a human reviews after ... |
| [`show-me-your-work`](show-me-your-work/SKILL.md) | pstack |  | Keep a reviewable decision trail for long-running or unattended work: a TSV log with one row per decision (what, why, evidence, result). ... |
| [`ketchup`](ketchup/SKILL.md) | pstack |  | Catch the user up on what changed in this chat since their last message, in plain words and small visuals. List every item waiting on the... |
| [`recall`](recall/SKILL.md) | pstack |  | Reconstruct your recent working context from your own chat history, live state, and the shared record (user reports, prior fixes, inciden... |
| [`typescript-best-practices`](typescript-best-practices/SKILL.md) | pstack |  | TypeScript best practices. Use when reading or editing any .ts or .tsx file. |
| [`how`](how/SKILL.md) | pstack |  | Use for \"how does X work\", code walkthroughs before changing something, and placement / ownership / layering questions (\"where should ... |
| [`why`](why/SKILL.md) | pstack |  | Use for 'why does X work this way', 'why we picked Y', design rationale, regressions, postmortems, or data-backed thresholds. Discovers a... |
| [`architect`](architect/SKILL.md) | pstack |  | Sketch types, signatures, and module structure before code, then stay in the loop while implementation fills in. Use for /architect, 'arc... |
| [`interrogate`](interrogate/SKILL.md) | pstack |  | Use for \"interrogate\", \"adversarial review\", \"multi-model review\", \"challenge this\", \"stress test this code\", \"find blind spot... |
| [`arena`](arena/SKILL.md) | pstack |  | Spawn N parallel candidates at the same task, pick a base, graft the strongest parts of the losers into it. Use for /arena, 'arena this',... |
| [`sharpen`](sharpen/SKILL.md) | pstack |  | Make a task deeper, not bigger, then rewrite the prompt. Use for /sharpen. |
| [`benchmark-checklist`](benchmark-checklist/SKILL.md) | pstack |  | Vet a perf measurement (limiter, tuning, limits, errors, repeatability, relevance, and whether the work happened) before you report or ac... |
| [`technical-writing`](technical-writing/SKILL.md) | pstack |  | Layered technical-writing standard: Diátaxis structure, Google developer style sentences, STE instruction rules, Global English syntax. U... |
| [`automate-me`](automate-me/SKILL.md) | pstack |  | Use for \"automate me\", \"create/update/refresh my -mode skill\", \"turn/capture my preferences or working style into a skill\", or want... |
| [`principle-attack-the-premise`](principle-attack-the-premise/SKILL.md) | pstack |  | Apply when two or more fixes that share one premise have failed the same gate. Write the premise down and test it directly before you wri... |
| [`principle-boundary-discipline`](principle-boundary-discipline/SKILL.md) | pstack |  | Apply when wiring validation, error handling, or framework adapters. Concentrate guards at system boundaries (CLI, config, network, exter... |
| [`principle-build-the-lever`](principle-build-the-lever/SKILL.md) | pstack |  | Apply to any non-trivial work, not just bulk work: edits, migrations, analyses, checks. Build the tool that does it or proves it (codemod... |
| [`principle-encode-lessons-in-structure`](principle-encode-lessons-in-structure/SKILL.md) | pstack |  | Apply when you catch yourself writing the same instruction a second time, or notice a recurring correction. Encode the rule as a lint, me... |
| [`principle-exhaust-the-design-space`](principle-exhaust-the-design-space/SKILL.md) | pstack |  | Apply when facing a novel UI interaction or architectural decision with no precedent in the codebase. Build 2-3 competing prototypes and ... |
| [`principle-experience-first`](principle-experience-first/SKILL.md) | pstack |  | Apply when product, UX, or feature-scope tradeoffs come up. Choose user delight over implementation convenience; ship fewer polished feat... |
| [`principle-explain-the-number`](principle-explain-the-number/SKILL.md) | pstack |  | Apply before you measure, and before you trust, report, or act on a number you measured: a speedup, a regression, a throughput, a latency... |
| [`principle-fix-root-causes`](principle-fix-root-causes/SKILL.md) | pstack |  | Apply when debugging. Trace each symptom back to the first place the system went wrong and fix it there. A guard is a fix only when the s... |
| [`principle-foundational-thinking`](principle-foundational-thinking/SKILL.md) | pstack |  | Apply before writing logic: choosing core types and data structures, sequencing scaffold-vs-feature work, asking what concurrent actors s... |
| [`principle-guard-the-context-window`](principle-guard-the-context-window/SKILL.md) | pstack |  | Apply when context is filling up: large outputs, long files, repeated reads, fan-out planning. Route bulk to subagents; keep summaries in... |
| [`principle-laziness-protocol`](principle-laziness-protocol/SKILL.md) | pstack |  | Apply when refactoring, evaluating diff size, or tempted to add abstractions, layers, or signal threading. Bias toward deletion and the s... |
| [`principle-make-operations-idempotent`](principle-make-operations-idempotent/SKILL.md) | pstack |  | Apply when designing commands, lifecycle steps, or processing loops that run amid crashes, restarts, and retries. Converge to the same en... |
| [`principle-migrate-callers-then-delete-legacy-apis`](principle-migrate-callers-then-delete-legacy-apis/SKILL.md) | pstack |  | Apply when introducing a new internal API while old callers still exist. Migrate callers and delete the old API in the same wave instead ... |
| [`principle-minimize-reader-load`](principle-minimize-reader-load/SKILL.md) | pstack |  | Apply when reviewing or shaping code that's hard to trace. Count layers between question and answer, and hidden state in the reader's hea... |
| [`principle-model-the-domain`](principle-model-the-domain/SKILL.md) | pstack |  | Apply when writing stateful logic, or when code branches a lot or repeats a shape assumption across files. |
| [`principle-never-block-on-the-human`](principle-never-block-on-the-human/SKILL.md) | pstack |  | Apply when tempted to ask 'should I do X?' on reversible work. |
| [`principle-outcome-oriented-execution`](principle-outcome-oriented-execution/SKILL.md) | pstack |  | Apply during planned rewrites and migrations with explicit phase boundaries. Converge on the target architecture; don't preserve smooth i... |
| [`principle-prove-it-works`](principle-prove-it-works/SKILL.md) | pstack |  | Apply after completing a task, before declaring done. Verify against the real artifact (run the feature, read the actual value, inspect t... |
| [`principle-redesign-from-first-principles`](principle-redesign-from-first-principles/SKILL.md) | pstack |  | Apply when integrating a new requirement into an existing design. |
| [`principle-separate-before-serializing-shared-state`](principle-separate-before-serializing-shared-state/SKILL.md) | pstack |  | Apply when concurrent actors might write to the same file, branch, key, or state object. Eliminate the sharing first; serialize structura... |
| [`principle-sequence-verifiable-units`](principle-sequence-verifiable-units/SKILL.md) | pstack |  | Apply to multi-step work (sweeps, migrations, runs of similar edits) and to how you stack commits and PRs. Break work into small units th... |
| [`principle-subtract-before-you-add`](principle-subtract-before-you-add/SKILL.md) | pstack |  | Apply when sequencing an addition, refactor, or rewrite. Remove dead code, redundant validators, and stub references first, then build on... |
| [`principle-test-behavior-not-implementation`](principle-test-behavior-not-implementation/SKILL.md) | pstack |  | Apply when you write, change, or keep a test. Assert what the code's users can observe, so that the test fails when that behavior breaks ... |
| [`principle-type-system-discipline`](principle-type-system-discipline/SKILL.md) | pstack |  | Apply when designing types, reviewing a function signature, or writing code in any statically-typed language. Make illegal states unrepre... |
| [`council`](council/SKILL.md) | council |  | Review or feedback from three delegates, at xhigh effort: the newest Claude Opus, the newest GPT Sol, and Grok 4.6. Trigger this if the user says 'council'. |
| [`sol-loop`](sol-loop/SKILL.md) | ai-skills |  | Have Codex review your change in rounds, with Grok and then a stronger Claude model as fallbacks. Use when the user says "sol loop". |
| [`no-slop-ui`](no-slop-ui/SKILL.md) | fleet | design | Build or restyle any UI without the AI-generated look: banned tells, type, color, layout, copy, and DESIGN.md rules, worked in passes with a screenshot critique. Use when building or restyling a screen. |

## Locky

[Locky](locky/README.md) is Fleet's opt-in, single-session fork of pstack. Use the [Locky catalog](locky/locky-skills.html) to find a skill.
