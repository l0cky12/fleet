# Skills catalog

Each folder here is one skill. `grill-me` and `grilling` are copied from [mattpocock/skills](https://github.com/mattpocock/skills). `council` comes from [fhlkfds/ai-skills](https://github.com/fhlkfds/ai-skills/tree/main/skills/council) (adapted from Theo Browne's [tstack](https://github.com/t3dotgg/tstack)) and runs three members: the newest Claude Opus, GPT Sol and GPT Astra. `teach-visual` is adapted from the [pstack-claude](https://github.com/michael-denyer/pstack-claude/blob/main/plugins/pstack/skills/teach/SKILL.md) `teach` skill, under the pstack [MIT license](LICENSE). `audit-agent-text` and `sol-loop` were written for Fleet. The copied skills are MIT, and each folder or its header names its license.

Fleet provides six short, standalone workflows inspired by [pstack](https://github.com/michael-denyer/pstack-claude) ([MIT](LICENSE)). Use the plain names below for Fleet versions. The full plugin workflows, including `poteto-mode`, `thermos`, `unslop`, `babysit` and `fix-ci`, remain available through the pstack plugin. INSTALL.md section 3c installs it. For bug fixes, features and PRs, use `poteto-mode`, which picks the matching playbook.

- `manifest.json` is the machine-readable list that `scripts/install-skills.py` reads.

## Skills (12)

| Skill | Source | Category | What it does |
|---|---|---|---|
| [`grill-me`](grill-me/SKILL.md) | mattpocock-skills | productivity | A relentless interview to sharpen a plan or design. Runs `grilling`. |
| [`grilling`](grilling/SKILL.md) | mattpocock-skills | productivity | The interview that `grill-me` runs. Use when the user says "grill". |
| [`council`](council/SKILL.md) | council |  | Review or feedback from three delegates at xhigh effort: the newest Claude Opus, GPT Sol and GPT Astra. Trigger this if the user says 'council'. |
| [`teach-visual`](teach-visual/SKILL.md) | pstack-claude | productivity | Teach a topic, change, or system as one self-contained HTML page built for ADHD readers: short color-coded cards, a step-by-step diagram, real command output, and a focus mode. Use for "teach me X" or "explain X visually". |
| [`audit-agent-text`](audit-agent-text/SKILL.md) | fleet | engineering | Cut a repo's agent-facing text (AGENTS.md, skills, rules, spec docs) down to what earns its context window, then test what is left across Claude, Codex and Grok. |
| [`sol-loop`](sol-loop/SKILL.md) | fleet | engineering | Review a diff for up to 3 rounds at medium effort. Codex chats use Claude Opus 5.6. Other chats use GPT-6.3 Astra. Use when the user says "sol loop". |
| [`blast-radius`](blast-radius/SKILL.md) | fleet | engineering | Use when asked what a change could break or who depends on it. |
| [`correct`](correct/SKILL.md) | fleet | engineering | Use when asked to prevent a recurring mistake in a project. |
| [`ketchup`](ketchup/SKILL.md) | fleet | productivity | Use when asked for ketchup or a quick catch-up on this thread. |
| [`create-verification-skill`](create-verification-skill/SKILL.md) | fleet | engineering | Use when asked to create a reusable project skill for testing real user workflows. |
| [`benchmark-checklist`](benchmark-checklist/SKILL.md) | fleet | engineering | Use when asked to benchmark a change or verify a performance claim. |
| [`engineering`](engineering/SKILL.md) | fleet | engineering | Use when asked for a focused engineering pass on a change. |
