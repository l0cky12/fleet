# Locky port inventory

> Update: `why` and 19 `principle-*` skills were later restored to the upstream pstack text ([cursor/plugins eb55343](https://github.com/cursor/plugins/tree/eb55343ae3a4756eb49fee9367d1e870992414b4/pstack/skills)). The sizes and savings below describe the earlier rewrite and are out of date for those skills.

## Choice and evidence

We chose A, a single-pass rewrite. Both variants completed the same three small jobs on Fleet at `67fcaca`. A used **62.8% fewer total model tokens** in this sample. It also had fewer skill-file tokens, fewer model calls, and fewer output tokens. B used fewer uncached input tokens because the runs saw different cache hit rates. Total tokens include cached input, so this comparison does not estimate a bill. One run per arm also leaves typical savings unmeasured.

Fleet's [rules](../rules/AGENTS.md), [installer](../scripts/install-skills.py), [machine notes](../machines/README.md), and the owner's local OpenBot role instructions and Deorbital docs guided the work. The port focuses on one accountable agent, named machines and repos, test copies, owner-observable checks, and short handoffs. The two December pstack setup sessions show explicit skill calls and a move toward larger model panels. The budget sheet trades those automatic panels for a single current session and an optional helper only when requested.

## Prototype measurement

| Prototype skill | Original pstack | A · one pass | B · compressed with helpers |
| --- | ---: | ---: | ---: |
| `no-comments` | 1,291 | 116 | 143 |
| `principle-prove-it-works` | 351 | 113 | 117 |
| `how` | 378 | 105 | 110 |
| Total | 2,020 | 334 | 370 |

The file sizes above count the prototype Markdown with `o200k_base`. The original pstack column measures files. The original workflows did not run as a third model arm.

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

One fresh Codex agent per arm used GPT-6.2 Sol at high effort. Arm B launched a read-only comment reviewer and installer explorer. Numbers come from the final cumulative `token_count` records for each agent and include repeated context, tool results, and reasoning. The parent coordinating the experiment was outside both runs.

Both arms removed repeated wording from a copy of Fleet's installer and preserved Python behavior and the reason for Claude's import. Both ran the real Codex install preview in an empty temporary home, confirmed the source skill exists, observed exit status 0, and confirmed the predicted link was absent. Both explained how the manifest, selection order, and filesystem links work. A kept the short collision comment. B removed it after tracing the behavior to the selection code. Either left the code behavior unchanged.

### Budget-model rerun

Both models ran the same three tasks at low effort, with the original prompts and prototype files against an archive of Fleet `67fcaca`. A ran in one session. For B, two independent helpers produced reports first, then a third session used them to complete the jobs. B's totals include all three sessions. T3's final per-turn usage records supplied the numbers. The totals include cached input and reasoning. These are one-run comparisons within each model. Cache warmth differed and the original run used nested helpers, so the figures do not establish a cross-model cost comparison or a general savings rate.

| Model and effort | A total | B total | A reduction | Tasks passed A / B |
| --- | ---: | ---: | ---: | ---: |
| GPT-6.2 Sol, high (original) | 216,689 | 581,870 | 62.8% | 3/3 · 3/3 |
| GPT-6 Luna, low | 250,277 | 522,687 | 52.1% | 2/3 · 3/3 |
| Claude Haiku 5.5, low | 729,038 | 882,216 | 17.4% | 3/3 · 2/3 |

Cached input was 215,040 in Luna A and 396,160 in Luna B, and 642,146 in Haiku A and 782,266 in Haiku B. Haiku also reported 73,736 and 86,200 cache-creation tokens, included in input. The non-completing initial B attempts were excluded from this comparison.

All four budget arms passed the dry run and source walkthrough. Luna A removed the operational reason for Claude's import. Haiku B kept the source unchanged and did not remove repetitive wording. Locky keeps the single-session design and now asks the comment pass to preserve reasons even when they can be inferred elsewhere. A focused Luna recheck with that wording preserved the reason and left both comment blocks intact, so it still did not complete the cleanup. The result supports a smaller default workflow and shows why the model choice still matters. Medium effort remains the configured default and was outside this experiment.

## Cheap-model check

This reruns the three jobs from the real three-task run on the Codex model that [the model configuration](locky-models.md) names: `gpt-6-luna` at medium effort. The run is one fresh agent, one run per job, so it is a single sample and not a bill. It shows how many tokens one run took and whether the jobs still passed.

| Real three-task run | A on GPT-6.2 Sol, high (above) | A on `gpt-6-luna`, medium |
| --- | ---: | ---: |
| Total tokens | 216,689 | 388,425 |
| Input tokens | 214,154 | 385,020 |
| Cached input (included above) | 180,224 | 346,624 |
| Output tokens (includes reasoning) | 2,535 | 3,405 |
| Model-usage events | 7 | 13 |
| Uncached input | 33,930 | 38,396 |
| Additional helpers | 0 | 0 |
| Tasks passed | 3/3 | 3/3 |

Same inputs as before: Fleet at `67fcaca` and the same three prototype skills (`no-comments`, `principle-prove-it-works`, `how`), one agent, no helpers. I rewrote the job prompts from the description in the section above, so they differ from the original prompts used in the budget-model rerun. That rerun used low effort and this one used medium. The effort also changed from high to medium, because the sheet's default is medium. Token counts come from the final cumulative `token_count` record of the session.

I checked each job myself:
- `no-comments`: the edited copy parses to the same syntax tree as the original, so behavior is unchanged, and the Claude import comment stayed. The original file was untouched.
- `principle-prove-it-works`: the agent predicted the `sol-loop` link, read exit status 0, and saw that the link was not created. Rerunning the same preview by hand gave the same result.
- `how`: the explanation of manifest, selection order, and links matched the installer code.

Nothing failed. Two things were worse on the cheap model. It used 79% more total tokens and 13 model calls against 7. It also removed only one of the installer's ten comment lines. The earlier run's outputs were not kept, so I cannot say whether that is fewer removals than before. This compares counts and pass checks, not answers.

## Source inventory

The original port was a one-time snapshot of [pstack-claude 659af62](https://github.com/michael-denyer/pstack-claude/tree/659af623a39f8265119e79eff784bf9338f39d58/plugins/pstack/skills). The table records its 68 suite entry points. Fleet maintains Locky independently and has since changed and added skills. The separate Grok startup shim sits outside the suite and has no Locky counterpart. The installed pstack snapshot at the time was older and did not have `reframe` in the main suite.

Source words are word-like groups with internal apostrophes and hyphens. Token columns use `o200k_base` over each complete `SKILL.md` including metadata. All original files together total **53,643** tokens. All Locky files total **8,529**, **84.1% fewer**. These totals compare instruction text. A normal run reads the invoked file.

The estimate for ranking one invocation adds 1,000 proxy tokens per planned helper to the skill-file tokens. The weight is a ranking assumption. It excludes model pricing, source files fetched at runtime, and retries. The role column calls out variable fan-out and conditional routes. The unchanged historical model sheet has four panel entries. Locky defaults to zero helper agents.

The last two columns count direct, non-negated `$pstack-*` mentions and explicit namespaced slash commands in 503 top-level Claude session logs, deduplicated by message ID. Three embedded dollar mentions of poteto-mode were excluded because they appeared in long quoted or contextual text. The raw JSON and XML were empty, the short text file was truncated, and the longer cached transcript was a tutorial rather than an interaction log. This count cannot see implicit routing, other runtimes, or missing logs. A zero marks a prune candidate for the owner's decision.

| Rank | pstack skill | Words | Source tokens | Planned roles | Rank estimate | Locky skill | Locky tokens | Dollar calls | Slash calls |
| ---: | --- | ---: | ---: | --- | ---: | --- | ---: | ---: | ---: |
| 1 | `arena` | 1,000 | 1,480 | 5 (4 candidates + 1 judge) | 6,480 | [`arena`](arena/SKILL.md) | 112 | 0 | 1 |
| 2 | `recall` | 1,100 | 1,528 | N history readers + one per source, 4 assumed for rank | 5,528 | [`recall`](recall/SKILL.md) | 699 | 0 | 0 |
| 3 | `poteto-mode` | 2,848 | 4,338 | 0 to N by playbook, 1 implementation helper assumed | 5,338 | [`locky-mode`](locky-mode/SKILL.md) | 376 | 2 | 60 |
| 4 | `interrogate` | 647 | 993 | 4 reviewers | 4,993 | [`interrogate`](interrogate/SKILL.md) | 118 | 0 | 0 |
| 5 | `automate-me` | 1,163 | 1,867 | N history readers, 3 in source example | 4,867 | [`automate-me`](automate-me/SKILL.md) | 121 | 0 | 0 |
| 6 | `maintain-verification-skill` | 819 | 1,170 | 1 reader per feature, 3 assumed for rank | 4,170 | [`maintain-verification-skill`](maintain-verification-skill/SKILL.md) | 141 | 0 | 0 |
| 7 | `swarm` | 744 | 1,123 | N workers, 3 assumed for rank, retries possible | 4,123 | [`swarm`](swarm/SKILL.md) | 144 | 0 | 0 |
| 8 | `poteto-help` | 2,439 | 3,865 | 0 | 3,865 | [`locky-help`](locky-help/SKILL.md) | 149 | 1 | 11 |
| 9 | `thermos` | 552 | 897 | 2 reviewers | 2,897 | [`thermos`](thermos/SKILL.md) | 417 | 0 | 0 |
| 10 | `show-me-your-work` | 1,165 | 1,728 | 1 independent reviewer | 2,728 | [`show-me-your-work`](show-me-your-work/SKILL.md) | 576 | 0 | 0 |
| 11 | `thermo-nuclear-code-quality-review` | 1,979 | 2,716 | 0 required, optional swarm | 2,716 | [`thermo-nuclear-code-quality-review`](thermo-nuclear-code-quality-review/SKILL.md) | 540 | 0 | 0 |
| 12 | `setup-pstack` | 1,735 | 2,605 | 0 | 2,605 | [`setup`](setup/SKILL.md) | 142 | 0 | 2 |
| 13 | `teach` | 1,040 | 1,364 | 1 indirectly via how when used | 2,364 | [`teach`](teach/SKILL.md) | 120 | 0 | 0 |
| 14 | `no-comments` | 844 | 1,291 | 1 comment reviewer, retry or architect when needed | 2,291 | [`no-comments`](no-comments/SKILL.md) | 123 | 0 | 0 |
| 15 | `statechart` | 1,722 | 2,217 | 0 | 2,217 | [`statechart`](statechart/SKILL.md) | 124 | 0 | 0 |
| 16 | `maintain-formal-verification-skill` | 1,308 | 1,690 | 0 | 1,690 | [`maintain-formal-verification-skill`](maintain-formal-verification-skill/SKILL.md) | 144 | 0 | 0 |
| 17 | `create-verification-skill` | 1,207 | 1,671 | 0 | 1,671 | [`create-verification-skill`](create-verification-skill/SKILL.md) | 151 | 0 | 0 |
| 18 | `babysit` | 1,006 | 1,583 | 0 | 1,583 | [`babysit`](babysit/SKILL.md) | 168 | 0 | 0 |
| 19 | `ketchup` | 1,199 | 1,438 | 0 | 1,438 | [`ketchup`](ketchup/SKILL.md) | 107 | 0 | 1 |
| 20 | `create-formal-verification-skill` | 1,076 | 1,397 | 0 | 1,397 | [`create-formal-verification-skill`](create-formal-verification-skill/SKILL.md) | 137 | 0 | 0 |
| 21 | `how` | 246 | 378 | 1 explorer and explainer | 1,378 | [`how`](how/SKILL.md) | 112 | 0 | 1 |
| 22 | `benchmark-checklist` | 856 | 1,157 | 0 | 1,157 | [`benchmark-checklist`](benchmark-checklist/SKILL.md) | 124 | 0 | 0 |
| 23 | `technical-writing` | 696 | 998 | 0 | 998 | [`technical-writing`](technical-writing/SKILL.md) | 116 | 0 | 0 |
| 24 | `figure-it-out` | 682 | 987 | 0 inline, optional N workers + judge | 987 | [`figure-it-out`](figure-it-out/SKILL.md) | 135 | 0 | 2 |
| 25 | `thermo-nuclear-review` | 711 | 893 | 0 | 893 | [`thermo-nuclear-review`](thermo-nuclear-review/SKILL.md) | 549 | 0 | 0 |
| 26 | `ketchup-video` | 702 | 855 | 0 | 855 | [`ketchup-video`](ketchup-video/SKILL.md) | 120 | 0 | 0 |
| 27 | `typescript-best-practices` | 457 | 802 | 0 | 802 | [`typescript-best-practices`](typescript-best-practices/SKILL.md) | 130 | 0 | 0 |
| 28 | `reflect` | 510 | 743 | 0 | 743 | [`reflect`](reflect/SKILL.md) | 685 | 0 | 0 |
| 29 | `tdd` | 511 | 652 | 0 | 652 | [`tdd`](tdd/SKILL.md) | 135 | 0 | 1 |
| 30 | `unslop` | 389 | 580 | 0 | 580 | [`unslop`](unslop/SKILL.md) | 243 | 0 | 0 |
| 31 | `correct` | 426 | 536 | 0 | 536 | [`correct`](correct/SKILL.md) | 109 | 0 | 0 |
| 32 | `make-pr-easy-to-review` | 326 | 496 | 0 | 496 | [`make-pr-easy-to-review`](make-pr-easy-to-review/SKILL.md) | 124 | 0 | 0 |
| 33 | `blast-radius` | 346 | 447 | 0 | 447 | [`blast-radius`](blast-radius/SKILL.md) | 118 | 0 | 0 |
| 34 | `architect` | 242 | 351 | 0 inline, 5 via arena for large or disputed designs | 351 | [`architect`](architect/SKILL.md) | 118 | 0 | 2 |
| 35 | `principle-prove-it-works` | 262 | 351 | 0 | 351 | [`principle-prove-it-works`](principle-prove-it-works/SKILL.md) | 137 | 0 | 0 |
| 36 | `principle-build-the-lever` | 241 | 330 | 0 required, optional N delegated workers | 330 | [`principle-build-the-lever`](principle-build-the-lever/SKILL.md) | 118 | 0 | 0 |
| 37 | `principle-test-behavior-not-implementation` | 245 | 314 | 0 | 314 | [`principle-test-behavior-not-implementation`](principle-test-behavior-not-implementation/SKILL.md) | 114 | 0 | 0 |
| 38 | `fix-ci` | 204 | 289 | 0 | 289 | [`fix-ci`](fix-ci/SKILL.md) | 111 | 0 | 0 |
| 39 | `reframe` | 234 | 282 | 0 | 282 | [`reframe`](reframe/SKILL.md) | 422 | 0 | 0 |
| 40 | `get-pr-comments` | 197 | 277 | 0 | 277 | [`get-pr-comments`](get-pr-comments/SKILL.md) | 113 | 0 | 0 |
| 41 | `principle-explain-the-number` | 194 | 274 | 0 | 274 | [`principle-explain-the-number`](principle-explain-the-number/SKILL.md) | 117 | 0 | 0 |
| 42 | `why` | 157 | 251 | 0 | 251 | [`why`](why/SKILL.md) | 104 | 0 | 0 |
| 43 | `principle-experience-first` | 170 | 237 | 0 | 237 | [`principle-experience-first`](principle-experience-first/SKILL.md) | 101 | 0 | 0 |
| 44 | `principle-fix-root-causes` | 181 | 236 | 0 | 236 | [`principle-fix-root-causes`](principle-fix-root-causes/SKILL.md) | 110 | 0 | 0 |
| 45 | `deslop` | 159 | 226 | 0 | 226 | [`deslop`](deslop/SKILL.md) | 106 | 0 | 0 |
| 46 | `principle-make-operations-idempotent` | 164 | 217 | 0 | 217 | [`principle-make-operations-idempotent`](principle-make-operations-idempotent/SKILL.md) | 116 | 0 | 0 |
| 47 | `principle-minimize-reader-load` | 154 | 212 | 0 | 212 | [`principle-minimize-reader-load`](principle-minimize-reader-load/SKILL.md) | 103 | 0 | 0 |
| 48 | `principle-model-the-domain` | 161 | 207 | 0 | 207 | [`principle-model-the-domain`](principle-model-the-domain/SKILL.md) | 107 | 0 | 0 |
| 49 | `principle-type-system-discipline` | 135 | 207 | 0 | 207 | [`principle-type-system-discipline`](principle-type-system-discipline/SKILL.md) | 105 | 0 | 0 |
| 50 | `principle-attack-the-premise` | 161 | 201 | 0 | 201 | [`principle-attack-the-premise`](principle-attack-the-premise/SKILL.md) | 110 | 0 | 0 |
| 51 | `fix-merge-conflicts` | 133 | 199 | 0 | 199 | [`fix-merge-conflicts`](fix-merge-conflicts/SKILL.md) | 120 | 0 | 0 |
| 52 | `what-did-i-get-done` | 135 | 199 | 0 | 199 | [`what-did-i-get-done`](what-did-i-get-done/SKILL.md) | 453 | 0 | 0 |
| 53 | `principle-never-block-on-the-human` | 128 | 197 | 0 | 197 | [`principle-never-block-on-the-human`](principle-never-block-on-the-human/SKILL.md) | 112 | 0 | 0 |
| 54 | `principle-separate-before-serializing-shared-state` | 137 | 196 | 0 | 196 | [`principle-separate-before-serializing-shared-state`](principle-separate-before-serializing-shared-state/SKILL.md) | 123 | 0 | 0 |
| 55 | `principle-sequence-verifiable-units` | 144 | 196 | 0 | 196 | [`principle-sequence-verifiable-units`](principle-sequence-verifiable-units/SKILL.md) | 113 | 0 | 0 |
| 56 | `principle-outcome-oriented-execution` | 127 | 192 | 0 | 192 | [`principle-outcome-oriented-execution`](principle-outcome-oriented-execution/SKILL.md) | 113 | 0 | 0 |
| 57 | `principle-boundary-discipline` | 133 | 182 | 0 | 182 | [`principle-boundary-discipline`](principle-boundary-discipline/SKILL.md) | 113 | 0 | 0 |
| 58 | `principle-subtract-before-you-add` | 123 | 178 | 0 | 178 | [`principle-subtract-before-you-add`](principle-subtract-before-you-add/SKILL.md) | 102 | 0 | 0 |
| 59 | `sharpen` | 140 | 172 | 0 | 172 | [`sharpen`](sharpen/SKILL.md) | 120 | 0 | 0 |
| 60 | `principle-foundational-thinking` | 108 | 155 | 0 | 155 | [`principle-foundational-thinking`](principle-foundational-thinking/SKILL.md) | 104 | 0 | 0 |
| 61 | `principle-redesign-from-first-principles` | 103 | 148 | 0 | 148 | [`principle-redesign-from-first-principles`](principle-redesign-from-first-principles/SKILL.md) | 110 | 0 | 0 |
| 62 | `principle-migrate-callers-then-delete-legacy-apis` | 83 | 128 | 0 | 128 | [`principle-migrate-callers-then-delete-legacy-apis`](principle-migrate-callers-then-delete-legacy-apis/SKILL.md) | 126 | 0 | 0 |
| 63 | `principle-laziness-protocol` | 75 | 123 | 0 | 123 | [`principle-laziness-protocol`](principle-laziness-protocol/SKILL.md) | 106 | 0 | 0 |
| 64 | `principle-encode-lessons-in-structure` | 80 | 115 | 0 | 115 | [`principle-encode-lessons-in-structure`](principle-encode-lessons-in-structure/SKILL.md) | 113 | 0 | 0 |
| 65 | `principle-guard-the-context-window` | 65 | 111 | 0 required, optional N evidence readers | 111 | [`principle-guard-the-context-window`](principle-guard-the-context-window/SKILL.md) | 118 | 0 | 0 |
| 66 | `principle-exhaust-the-design-space` | 51 | 77 | 0 | 77 | [`principle-exhaust-the-design-space`](principle-exhaust-the-design-space/SKILL.md) | 112 | 0 | 0 |
| 67 | `bro` | 46 | 64 | 0 | 64 | [`bro`](bro/SKILL.md) | 94 | 0 | 1 |
| 68 | `in-your-own-words` | 44 | 64 | 0 | 64 | [`in-your-own-words`](in-your-own-words/SKILL.md) | 103 | 0 | 1 |
