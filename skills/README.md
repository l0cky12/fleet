# Skills catalog

Each folder here is one skill. `retro` is copied from [mattpocock/skills](https://github.com/mattpocock/skills). `council` comes from [fhlkfds/ai-skills](https://github.com/fhlkfds/ai-skills/tree/main/skills/council) (adapted from Theo Browne's [tstack](https://github.com/t3dotgg/tstack)) and runs three members: the newest Claude Opus, GPT Sol and GPT Astra. `teach-visual` is adapted from the [pstack-claude](https://github.com/michael-denyer/pstack-claude/blob/main/plugins/pstack/skills/teach/SKILL.md) `teach` skill. `bug-fix`, `feature` and `opening-a-pr` are adapted from pstack-claude's `poteto-mode` playbooks, under the pstack [MIT license](LICENSE). `audit-agent-text` and `sol-loop` were written for Fleet. The copied skills are MIT, and each folder or its header names its license.

Everything else from pstack, including `poteto-mode`, `thermos`, `unslop`, `babysit` and `fix-ci`, comes from the pstack plugin. INSTALL.md section 3c installs it.

- `manifest.json` is the machine-readable list that `scripts/install-skills.py` reads.

## Skills (8)

| Skill | Source | Category | What it does |
|---|---|---|---|
| [`retro`](retro/SKILL.md) | mattpocock-skills | engineering | Conduct a retrospective on a coding session. |
| [`council`](council/SKILL.md) | council |  | Review or feedback from three delegates at xhigh effort: the newest Claude Opus, GPT Sol and GPT Astra. Trigger this if the user says 'council'. |
| [`teach-visual`](teach-visual/SKILL.md) | pstack-claude | productivity | Teach a topic, change, or system as one self-contained HTML page built for ADHD readers: short color-coded cards, a step-by-step diagram, real command output, and a focus mode. Use for "teach me X" or "explain X visually". |
| [`audit-agent-text`](audit-agent-text/SKILL.md) | fleet | engineering | Cut a repo's agent-facing text (AGENTS.md, skills, rules, spec docs) down to what earns its context window, then test what is left across Claude, Codex and Grok. |
| [`bug-fix`](bug-fix/SKILL.md) | pstack-claude | engineering | Fix a bug from evidence: reproduce it, find the first wrong state, fix only that. |
| [`feature`](feature/SKILL.md) | pstack-claude | engineering | Build a feature in small checked steps with the data shape chosen first. |
| [`opening-a-pr`](opening-a-pr/SKILL.md) | pstack-claude | engineering | Open a pull request with a short description a reviewer can check. |
| [`sol-loop`](sol-loop/SKILL.md) | fleet | engineering | Have GPT Sol review your diff in rounds (3, or 5 for risky changes) with the smallest fixes, before or after opening a PR. Use when the user says "sol loop". |
