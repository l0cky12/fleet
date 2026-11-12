# Skills catalog

Each folder here is one skill. They come from [mattpocock/skills](https://github.com/mattpocock/skills) (MIT; each skill folder carries the license).

- `manifest.json` is the machine-readable list that `scripts/install-skills.py` reads.

## Skills (39)

| Skill | Source | Category | What it does |
|---|---|---|---|
| [`ask-matt`](ask-matt/SKILL.md) | mattpocock-skills | engineering | Ask which skill or flow fits your situation. A router over the skills in this repo. |
| [`code-review`](code-review/SKILL.md) | mattpocock-skills | engineering | Review the changes since a fixed point (commit, branch, tag, or merge-base) along two axes: Standards (does the code follow this repo's d... |
| [`codebase-design`](codebase-design/SKILL.md) | mattpocock-skills | engineering | Shared vocabulary for designing deep modules. Use when the user wants to design or improve a module's interface, find deepening opportuni... |
| [`diagnosing-bugs`](diagnosing-bugs/SKILL.md) | mattpocock-skills | engineering | Diagnosis loop for hard bugs and performance regressions. Use when the user says "diagnose"/"debug this", or reports something broken/thr... |
| [`domain-modeling`](domain-modeling/SKILL.md) | mattpocock-skills | engineering | Build and sharpen a project's domain model. Use when discussing codebase terminology, writing or editing a GLOSSARY.md, or recording or e... |
| [`grill-with-docs`](grill-with-docs/SKILL.md) | mattpocock-skills | engineering | A relentless interview to sharpen a plan or design, which also creates docs (ADR's and glossary) as we go. |
| [`implement`](implement/SKILL.md) | mattpocock-skills | engineering | Implement a piece of work based on a spec or set of tickets. |
| [`implement-spec`](implement-spec/SKILL.md) | mattpocock-skills | engineering | Implement the result of /to-spec and /to-tickets in code. |
| [`improve-codebase-architecture`](improve-codebase-architecture/SKILL.md) | mattpocock-skills | engineering | Scan a codebase for deepening opportunities, present them as a visual HTML report, then grill through whichever one you pick. |
| [`pr`](pr/SKILL.md) | mattpocock-skills | engineering | Use when writing a PR body. |
| [`prototype`](prototype/SKILL.md) | mattpocock-skills | engineering | Build a throwaway prototype to answer a design question. Use when the user wants to sanity-check whether a state model or logic feels rig... |
| [`research`](research/SKILL.md) | mattpocock-skills | engineering | Investigate a question against high-trust primary sources and capture the findings as a Markdown file in the repo. Use when the user want... |
| [`retro`](retro/SKILL.md) | mattpocock-skills | engineering | Conduct a retrospective on a coding session. |
| [`setup-matt-pocock-skills`](setup-matt-pocock-skills/SKILL.md) | mattpocock-skills | engineering | Configure this repo for the engineering skills: set up its issue tracker, triage label vocabulary, and domain doc layout. Run once before... |
| [`tdd`](tdd/SKILL.md) | mattpocock-skills | engineering | Test-driven development. Use when the user wants to build features or fix bugs test-first, mentions "red-green-refactor", or wants integr... |
| [`to-spec`](to-spec/SKILL.md) | mattpocock-skills | engineering | Turn the current conversation into a spec and publish it to the project issue tracker: no interview, just synthesis of what you've alread... |
| [`to-tickets`](to-tickets/SKILL.md) | mattpocock-skills | engineering | Break a plan, spec, or the current conversation into a set of tracer-bullet tickets, each declaring its blocking edges, published to the ... |
| [`triage`](triage/SKILL.md) | mattpocock-skills | engineering | Move issues and external PRs through a state machine of triage roles, categorise, verify, grill if needed, and write agent-ready briefs. |
| [`wayfinder`](wayfinder/SKILL.md) | mattpocock-skills | engineering | Plan a huge chunk of work (more than one agent session can hold) as a shared map of decision tickets on your issue tracker, and resolve t... |
| [`wizard`](wizard/SKILL.md) | mattpocock-skills | engineering | Generate an interactive bash wizard that walks a human through steps only they can perform. Use when provisioning infrastructure, setting... |
| [`chief-of-staff`](chief-of-staff/SKILL.md) | mattpocock-skills | in-progress | Pursue a long-running goal in a single session by co-ordinating subagents. |
| [`claude-handoff`](claude-handoff/SKILL.md) | mattpocock-skills | in-progress | Hand the current conversation off to a fresh background agent that picks up the work immediately. |
| [`loop-me`](loop-me/SKILL.md) | mattpocock-skills | in-progress | Grill me about specs for the workflows I want to build, within this workspace. |
| [`setup-ts-deep-modules`](setup-ts-deep-modules/SKILL.md) | mattpocock-skills | in-progress | Wire dependency-cruiser into a TypeScript repo so each package is a deep module, with implementation hidden in subfolders and reachable o... |
| [`software-factory`](software-factory/SKILL.md) | mattpocock-skills | in-progress | Shared language for designing a software factory: the tasks it runs and the services it plugs into. |
| [`writing-beats`](writing-beats/SKILL.md) | mattpocock-skills | in-progress | Writing, exploit; assemble raw material into a journey of beats, grounding each term before a beat leans on it. |
| [`writing-fragments`](writing-fragments/SKILL.md) | mattpocock-skills | in-progress | Writing, explore: mine raw fragments, no structure yet. |
| [`writing-shape`](writing-shape/SKILL.md) | mattpocock-skills | in-progress | Writing, exploit: shape raw material into an article, paragraph by paragraph. |
| [`git-guardrails-claude-code`](git-guardrails-claude-code/SKILL.md) | mattpocock-skills | misc | Set up Claude Code hooks to block dangerous git commands (push, reset --hard, clean, branch -D, etc.) before they execute. Use when user ... |
| [`migrate-to-shoehorn`](migrate-to-shoehorn/SKILL.md) | mattpocock-skills | misc | Migrate test files from `as` type assertions to @total-typescript/shoehorn. Use when user mentions shoehorn, wants to replace `as` in tes... |
| [`scaffold-exercises`](scaffold-exercises/SKILL.md) | mattpocock-skills | misc | Create exercise directory structures with sections, problems, solutions, and explainers that pass linting. Use when user wants to scaffol... |
| [`setup-pre-commit`](setup-pre-commit/SKILL.md) | mattpocock-skills | misc | Set up Husky pre-commit hooks with lint-staged (Prettier), type checking, and tests in the current repo. Use when user wants to add pre-c... |
| [`grill-me`](grill-me/SKILL.md) | mattpocock-skills | productivity | A relentless interview to sharpen a plan or design. |
| [`grilling`](grilling/SKILL.md) | mattpocock-skills | productivity | Grill the user relentlessly about a plan, decision, or idea. Use when the user wants to stress-test their thinking, or uses any 'grill' t... |
| [`handoff`](handoff/SKILL.md) | mattpocock-skills | productivity | Compact the current conversation into a handoff document for another agent to pick up. |
| [`teach`](teach/SKILL.md) | mattpocock-skills | productivity | Teach the user a new skill or concept, within this workspace. |
| [`to-questionnaire`](to-questionnaire/SKILL.md) | mattpocock-skills | productivity | Turn a decision you can't fully answer into a questionnaire for someone else to fill in. |
| [`wait-what`](wait-what/SKILL.md) | mattpocock-skills | productivity | Stop. That last message did not land: re-pitch it. |
| [`writing-for-agents`](writing-for-agents/SKILL.md) | mattpocock-skills | productivity | Writing documents for agents. Use when creating or editing skills, or modifying AGENTS.md or CLAUDE.md. |
