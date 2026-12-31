# Skills catalog

Each folder here is one skill. `retro` is copied from [mattpocock/skills](https://github.com/mattpocock/skills). `council` comes from [fhlkfds/ai-skills](https://github.com/fhlkfds/ai-skills/tree/main/skills/council) (adapted from Theo Browne's [tstack](https://github.com/t3dotgg/tstack)) and runs three members: the newest Claude Opus, GPT Sol and GPT Astra. `teach-visual` is adapted from the [pstack-claude](https://github.com/michael-denyer/pstack-claude/blob/main/plugins/pstack/skills/teach/SKILL.md) `teach` skill, under the pstack [MIT license](LICENSE). `audit-agent-text` and `sol-loop` were written for Fleet. The copied skills are MIT, and each folder or its header names its license.

Everything else from pstack, including `poteto-mode`, `thermos`, `unslop`, `babysit` and `fix-ci`, comes from the pstack plugin. INSTALL.md section 3c installs it. For bug fixes, features and PRs, use `poteto-mode`, which picks the matching playbook.

- `manifest.json` is the machine-readable list that `scripts/install-skills.py` reads.

## Skills (8)

| Skill | Source | Category | What it does |
|---|---|---|---|
| [`retro`](retro/SKILL.md) | mattpocock-skills | engineering | Conduct a retrospective on a coding session. |
| [`council`](council/SKILL.md) | council |  | Preview new designs first. Routine reviews use up to two rounds at high effort with the newest Claude Opus, GPT Sol and GPT Astra. Trigger this if the user says 'council'. |
| [`teach-visual`](teach-visual/SKILL.md) | pstack-claude | productivity | Teach a topic, change, or system as one self-contained HTML page built for ADHD readers: short color-coded cards, a step-by-step diagram, real command output, and a focus mode. Use for "teach me X" or "explain X visually". |
| [`audit-agent-text`](audit-agent-text/SKILL.md) | fleet | engineering | Cut a repo's agent-facing text (AGENTS.md, skills, rules, spec docs) down to what earns its context window, then test what is left across Claude, Codex and Grok. |
| [`sol-loop`](sol-loop/SKILL.md) | fleet | engineering | Review a diff for up to 3 rounds at medium effort. Codex chats use Claude Opus 5.6. Other chats use GPT-6.3 Astra. Use when the user says "sol loop". |
| [`pr-watch`](pr-watch/SKILL.md) | fleet | engineering | Use when asked to watch a PR or when the requested action depends on checks or reviews. |
| [`hunt`](hunt/SKILL.md) | fleet | engineering | Use for open-ended optimization hunts and recurring autonomous investigations. |
| [`two-strikes`](two-strikes/SKILL.md) | fleet | engineering | Use after two distinct attempted fixes fail to resolve the same underlying error. |
