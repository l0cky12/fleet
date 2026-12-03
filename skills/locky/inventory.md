# Locky port inventory

## Choice and evidence

We chose A, a single-pass rewrite. Both variants completed the same three small jobs on Fleet at `67fcaca`. A used **62.8% fewer total model tokens** in this sample. It also had fewer skill-file tokens, fewer model calls, and fewer output tokens. B used fewer uncached input tokens because the runs saw different cache hit rates. Total tokens include cached input, so this comparison does not estimate a bill. One run per arm also leaves typical savings unmeasured.

Fleet's [rules](../../rules/AGENTS.md), [installer](../../scripts/install-skills.py), [machine notes](../../machines/README.md), and the owner's local OpenBot role instructions and Deorbital docs guided the work. The port focuses on one accountable agent, named machines and repos, test copies, owner-observable checks, and short handoffs. The two December pstack setup sessions show explicit skill calls and a move toward larger model panels. The budget sheet trades those automatic panels for a single current session and an optional helper only when requested.

## Prototype measurement

| Prototype skill | Original pstack | A · one pass | B · compressed with helpers |
| --- | ---: | ---: | ---: |
| `no-comments` | 1,291 | 116 | 143 |
| `principle-prove-it-works` | 351 | 113 | 117 |
| `how` | 378 | 105 | 110 |
| Total | 2,020 | 334 | 370 |

The file sizes above count the prototype Markdown with `o200k_base`. The final shipped sizes below include invocation metadata. The original pstack column measures files. The original workflows did not run as a third model arm.

| Real three-task run | A · one pass | B · compressed with helpers |
| --- | ---: | ---: |
| Total tokens | 216,689 | 581,870 |
| Input tokens | 214,154 | 577,154 |
| Cached input (included above) | 180,224 | 562,944 |
| Output tokens (includes reasoning) | 2,535 | 4,716 |
| Model-usage events | 7 | 19 |
| Uncached input | 33,930 | 14,210 |
| Additional helpers | 0 | 2 |
| Tasks passed | 3/3 | 3/3 |

One fresh Codex agent per arm used the same GPT-6.2 Sol model and high effort. Arm B launched a read-only comment reviewer and installer explorer. Numbers come from the final cumulative `token_count` records for each agent and include repeated context, tool results, and reasoning. The parent coordinating the experiment was outside both runs. This test did not compare model prices or try the shipped medium-effort setting.

Both arms removed repeated wording from a copy of Fleet's installer and preserved Python behavior and the reason for Claude's import. Both ran the real Codex install preview in an empty temporary home, confirmed the source skill exists, observed exit status 0, and confirmed the predicted link was absent. Both explained how the manifest, selection order, and filesystem links work. A kept the short collision comment. B removed it after tracing the behavior to the selection code. Either left the code behavior unchanged.

## Source inventory

Source is [canonical pstack-claude 659af62](https://github.com/michael-denyer/pstack-claude/tree/659af623a39f8265119e79eff784bf9338f39d58/plugins/pstack/skills). Its 68 suite entry points are included. The separate Grok startup shim sits outside the suite and has no Locky counterpart. The installed pstack snapshot was older and did not have `reframe` in the main suite.

Source words are word-like groups with internal apostrophes and hyphens. Token columns use `o200k_base` over each complete `SKILL.md` including metadata. All original files together total **53,643** tokens. All Locky files total **8,783**, **83.6% fewer**. These totals compare instruction text. A normal run reads the invoked file.

The estimate for ranking one invocation adds 1,000 proxy tokens per planned helper to the skill-file tokens. The weight is a ranking assumption. It excludes model pricing, source files fetched at runtime, and retries. The role column calls out variable fan-out and conditional routes. The unchanged historical model sheet has four panel entries. Locky defaults to zero helper agents.

The last two columns count direct, non-negated `$pstack-*` mentions and explicit namespaced slash commands in 503 top-level Claude session logs, deduplicated by message ID. Three embedded dollar mentions of poteto-mode were excluded because they appeared in long quoted or contextual text. The raw JSON and XML were empty, the short text file was truncated, and the longer cached transcript was a tutorial rather than an interaction log. This count cannot see implicit routing, other runtimes, or missing logs. A zero marks a prune candidate for the owner's decision.

| Rank | pstack skill | Words | Source tokens | Planned roles | Rank estimate | Locky skill | Locky tokens | Dollar calls | Slash calls |
| ---: | --- | ---: | ---: | --- | ---: | --- | ---: | ---: | ---: |
| 1 | `arena` | 1,000 | 1,480 | 5 (4 candidates + 1 judge) | 6,480 | [`locky-arena`](locky-arena/SKILL.md) | 115 | 0 | 1 |
| 2 | `recall` | 1,100 | 1,528 | N history readers + one per source, 4 assumed for rank | 5,528 | [`locky-recall`](locky-recall/SKILL.md) | 121 | 0 | 0 |
| 3 | `poteto-mode` | 2,848 | 4,338 | 0 to N by playbook, 1 implementation helper assumed | 5,338 | [`locky-mode`](locky-mode/SKILL.md) | 388 | 2 | 60 |
| 4 | `interrogate` | 647 | 993 | 4 reviewers | 4,993 | [`locky-interrogate`](locky-interrogate/SKILL.md) | 120 | 0 | 0 |
| 5 | `automate-me` | 1,163 | 1,867 | N history readers, 3 in source example | 4,867 | [`locky-automate-me`](locky-automate-me/SKILL.md) | 125 | 0 | 0 |
| 6 | `maintain-verification-skill` | 819 | 1,170 | 1 reader per feature, 3 assumed for rank | 4,170 | [`locky-maintain-verification-skill`](locky-maintain-verification-skill/SKILL.md) | 144 | 0 | 0 |
| 7 | `swarm` | 744 | 1,123 | N workers, 3 assumed for rank, retries possible | 4,123 | [`locky-swarm`](locky-swarm/SKILL.md) | 152 | 0 | 0 |
| 8 | `poteto-help` | 2,439 | 3,865 | 0 | 3,865 | [`locky-help`](locky-help/SKILL.md) | 162 | 1 | 11 |
| 9 | `thermos` | 552 | 897 | 2 reviewers | 2,897 | [`locky-thermos`](locky-thermos/SKILL.md) | 135 | 0 | 0 |
| 10 | `show-me-your-work` | 1,165 | 1,728 | 1 independent reviewer | 2,728 | [`locky-show-me-your-work`](locky-show-me-your-work/SKILL.md) | 127 | 0 | 0 |
| 11 | `thermo-nuclear-code-quality-review` | 1,979 | 2,716 | 0 required, optional swarm | 2,716 | [`locky-thermo-nuclear-code-quality-review`](locky-thermo-nuclear-code-quality-review/SKILL.md) | 126 | 0 | 0 |
| 12 | `setup-pstack` | 1,735 | 2,605 | 0 | 2,605 | [`locky-setup-locky`](locky-setup-locky/SKILL.md) | 147 | 0 | 2 |
| 13 | `teach` | 1,040 | 1,364 | 1 indirectly via how when used | 2,364 | [`locky-teach`](locky-teach/SKILL.md) | 123 | 0 | 0 |
| 14 | `no-comments` | 844 | 1,291 | 1 comment reviewer, retry or architect when needed | 2,291 | [`locky-no-comments`](locky-no-comments/SKILL.md) | 125 | 0 | 0 |
| 15 | `statechart` | 1,722 | 2,217 | 0 | 2,217 | [`locky-statechart`](locky-statechart/SKILL.md) | 126 | 0 | 0 |
| 16 | `maintain-formal-verification-skill` | 1,308 | 1,690 | 0 | 1,690 | [`locky-maintain-formal-verification-skill`](locky-maintain-formal-verification-skill/SKILL.md) | 147 | 0 | 0 |
| 17 | `create-verification-skill` | 1,207 | 1,671 | 0 | 1,671 | [`locky-create-verification-skill`](locky-create-verification-skill/SKILL.md) | 153 | 0 | 0 |
| 18 | `babysit` | 1,006 | 1,583 | 0 | 1,583 | [`locky-babysit`](locky-babysit/SKILL.md) | 175 | 0 | 0 |
| 19 | `ketchup` | 1,199 | 1,438 | 0 | 1,438 | [`locky-ketchup`](locky-ketchup/SKILL.md) | 110 | 0 | 1 |
| 20 | `create-formal-verification-skill` | 1,076 | 1,397 | 0 | 1,397 | [`locky-create-formal-verification-skill`](locky-create-formal-verification-skill/SKILL.md) | 139 | 0 | 0 |
| 21 | `how` | 246 | 378 | 1 explorer and explainer | 1,378 | [`locky-how`](locky-how/SKILL.md) | 114 | 0 | 1 |
| 22 | `benchmark-checklist` | 856 | 1,157 | 0 | 1,157 | [`locky-benchmark-checklist`](locky-benchmark-checklist/SKILL.md) | 127 | 0 | 0 |
| 23 | `technical-writing` | 696 | 998 | 0 | 998 | [`locky-technical-writing`](locky-technical-writing/SKILL.md) | 119 | 0 | 0 |
| 24 | `figure-it-out` | 682 | 987 | 0 inline, optional N workers + judge | 987 | [`locky-figure-it-out`](locky-figure-it-out/SKILL.md) | 138 | 0 | 2 |
| 25 | `thermo-nuclear-review` | 711 | 893 | 0 | 893 | [`locky-thermo-nuclear-review`](locky-thermo-nuclear-review/SKILL.md) | 158 | 0 | 0 |
| 26 | `ketchup-video` | 702 | 855 | 0 | 855 | [`locky-ketchup-video`](locky-ketchup-video/SKILL.md) | 123 | 0 | 0 |
| 27 | `typescript-best-practices` | 457 | 802 | 0 | 802 | [`locky-typescript-best-practices`](locky-typescript-best-practices/SKILL.md) | 132 | 0 | 0 |
| 28 | `reflect` | 510 | 743 | 0 | 743 | [`locky-reflect`](locky-reflect/SKILL.md) | 121 | 0 | 0 |
| 29 | `tdd` | 511 | 652 | 0 | 652 | [`locky-tdd`](locky-tdd/SKILL.md) | 137 | 0 | 1 |
| 30 | `unslop` | 389 | 580 | 0 | 580 | [`locky-unslop`](locky-unslop/SKILL.md) | 245 | 0 | 0 |
| 31 | `correct` | 426 | 536 | 0 | 536 | [`locky-correct`](locky-correct/SKILL.md) | 112 | 0 | 0 |
| 32 | `make-pr-easy-to-review` | 326 | 496 | 0 | 496 | [`locky-make-pr-easy-to-review`](locky-make-pr-easy-to-review/SKILL.md) | 127 | 0 | 0 |
| 33 | `blast-radius` | 346 | 447 | 0 | 447 | [`locky-blast-radius`](locky-blast-radius/SKILL.md) | 121 | 0 | 0 |
| 34 | `architect` | 242 | 351 | 0 inline, 5 via arena for large or disputed designs | 351 | [`locky-architect`](locky-architect/SKILL.md) | 121 | 0 | 2 |
| 35 | `principle-prove-it-works` | 262 | 351 | 0 | 351 | [`locky-principle-prove-it-works`](locky-principle-prove-it-works/SKILL.md) | 141 | 0 | 0 |
| 36 | `principle-build-the-lever` | 241 | 330 | 0 required, optional N delegated workers | 330 | [`locky-principle-build-the-lever`](locky-principle-build-the-lever/SKILL.md) | 122 | 0 | 0 |
| 37 | `principle-test-behavior-not-implementation` | 245 | 314 | 0 | 314 | [`locky-principle-test-behavior-not-implementation`](locky-principle-test-behavior-not-implementation/SKILL.md) | 118 | 0 | 0 |
| 38 | `fix-ci` | 204 | 289 | 0 | 289 | [`locky-fix-ci`](locky-fix-ci/SKILL.md) | 114 | 0 | 0 |
| 39 | `reframe` | 234 | 282 | 0 | 282 | [`locky-reframe`](locky-reframe/SKILL.md) | 110 | 0 | 0 |
| 40 | `get-pr-comments` | 197 | 277 | 0 | 277 | [`locky-get-pr-comments`](locky-get-pr-comments/SKILL.md) | 115 | 0 | 0 |
| 41 | `principle-explain-the-number` | 194 | 274 | 0 | 274 | [`locky-principle-explain-the-number`](locky-principle-explain-the-number/SKILL.md) | 121 | 0 | 0 |
| 42 | `why` | 157 | 251 | 0 | 251 | [`locky-why`](locky-why/SKILL.md) | 107 | 0 | 0 |
| 43 | `principle-experience-first` | 170 | 237 | 0 | 237 | [`locky-principle-experience-first`](locky-principle-experience-first/SKILL.md) | 105 | 0 | 0 |
| 44 | `principle-fix-root-causes` | 181 | 236 | 0 | 236 | [`locky-principle-fix-root-causes`](locky-principle-fix-root-causes/SKILL.md) | 114 | 0 | 0 |
| 45 | `deslop` | 159 | 226 | 0 | 226 | [`locky-deslop`](locky-deslop/SKILL.md) | 108 | 0 | 0 |
| 46 | `principle-make-operations-idempotent` | 164 | 217 | 0 | 217 | [`locky-principle-make-operations-idempotent`](locky-principle-make-operations-idempotent/SKILL.md) | 120 | 0 | 0 |
| 47 | `principle-minimize-reader-load` | 154 | 212 | 0 | 212 | [`locky-principle-minimize-reader-load`](locky-principle-minimize-reader-load/SKILL.md) | 107 | 0 | 0 |
| 48 | `principle-model-the-domain` | 161 | 207 | 0 | 207 | [`locky-principle-model-the-domain`](locky-principle-model-the-domain/SKILL.md) | 111 | 0 | 0 |
| 49 | `principle-type-system-discipline` | 135 | 207 | 0 | 207 | [`locky-principle-type-system-discipline`](locky-principle-type-system-discipline/SKILL.md) | 109 | 0 | 0 |
| 50 | `principle-attack-the-premise` | 161 | 201 | 0 | 201 | [`locky-principle-attack-the-premise`](locky-principle-attack-the-premise/SKILL.md) | 114 | 0 | 0 |
| 51 | `fix-merge-conflicts` | 133 | 199 | 0 | 199 | [`locky-fix-merge-conflicts`](locky-fix-merge-conflicts/SKILL.md) | 123 | 0 | 0 |
| 52 | `what-did-i-get-done` | 135 | 199 | 0 | 199 | [`locky-what-did-i-get-done`](locky-what-did-i-get-done/SKILL.md) | 126 | 0 | 0 |
| 53 | `principle-never-block-on-the-human` | 128 | 197 | 0 | 197 | [`locky-principle-never-block-on-the-human`](locky-principle-never-block-on-the-human/SKILL.md) | 116 | 0 | 0 |
| 54 | `principle-separate-before-serializing-shared-state` | 137 | 196 | 0 | 196 | [`locky-principle-separate-before-serializing-shared-state`](locky-principle-separate-before-serializing-shared-state/SKILL.md) | 127 | 0 | 0 |
| 55 | `principle-sequence-verifiable-units` | 144 | 196 | 0 | 196 | [`locky-principle-sequence-verifiable-units`](locky-principle-sequence-verifiable-units/SKILL.md) | 117 | 0 | 0 |
| 56 | `principle-outcome-oriented-execution` | 127 | 192 | 0 | 192 | [`locky-principle-outcome-oriented-execution`](locky-principle-outcome-oriented-execution/SKILL.md) | 117 | 0 | 0 |
| 57 | `principle-boundary-discipline` | 133 | 182 | 0 | 182 | [`locky-principle-boundary-discipline`](locky-principle-boundary-discipline/SKILL.md) | 117 | 0 | 0 |
| 58 | `principle-subtract-before-you-add` | 123 | 178 | 0 | 178 | [`locky-principle-subtract-before-you-add`](locky-principle-subtract-before-you-add/SKILL.md) | 106 | 0 | 0 |
| 59 | `sharpen` | 140 | 172 | 0 | 172 | [`locky-sharpen`](locky-sharpen/SKILL.md) | 124 | 0 | 0 |
| 60 | `principle-foundational-thinking` | 108 | 155 | 0 | 155 | [`locky-principle-foundational-thinking`](locky-principle-foundational-thinking/SKILL.md) | 108 | 0 | 0 |
| 61 | `principle-redesign-from-first-principles` | 103 | 148 | 0 | 148 | [`locky-principle-redesign-from-first-principles`](locky-principle-redesign-from-first-principles/SKILL.md) | 114 | 0 | 0 |
| 62 | `principle-migrate-callers-then-delete-legacy-apis` | 83 | 128 | 0 | 128 | [`locky-principle-migrate-callers-then-delete-legacy-apis`](locky-principle-migrate-callers-then-delete-legacy-apis/SKILL.md) | 130 | 0 | 0 |
| 63 | `principle-laziness-protocol` | 75 | 123 | 0 | 123 | [`locky-principle-laziness-protocol`](locky-principle-laziness-protocol/SKILL.md) | 110 | 0 | 0 |
| 64 | `principle-encode-lessons-in-structure` | 80 | 115 | 0 | 115 | [`locky-principle-encode-lessons-in-structure`](locky-principle-encode-lessons-in-structure/SKILL.md) | 117 | 0 | 0 |
| 65 | `principle-guard-the-context-window` | 65 | 111 | 0 required, optional N evidence readers | 111 | [`locky-principle-guard-the-context-window`](locky-principle-guard-the-context-window/SKILL.md) | 122 | 0 | 0 |
| 66 | `principle-exhaust-the-design-space` | 51 | 77 | 0 | 77 | [`locky-principle-exhaust-the-design-space`](locky-principle-exhaust-the-design-space/SKILL.md) | 116 | 0 | 0 |
| 67 | `bro` | 46 | 64 | 0 | 64 | [`locky-bro`](locky-bro/SKILL.md) | 97 | 0 | 1 |
| 68 | `in-your-own-words` | 44 | 64 | 0 | 64 | [`locky-in-your-own-words`](locky-in-your-own-words/SKILL.md) | 105 | 0 | 1 |
