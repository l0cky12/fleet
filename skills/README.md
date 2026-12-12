# Skills catalog

Each folder here is one skill, copied from [mattpocock/skills](https://github.com/mattpocock/skills), except `council`, which comes from [fhlkfds/ai-skills](https://github.com/fhlkfds/ai-skills/tree/main/skills/council) (adapted from Theo Browne's [tstack](https://github.com/t3dotgg/tstack)) and pins its two members to Claude Opus 5.5 and GPT 6.1 Sol, and `teach-visual`, which is adapted from the [pstack-claude](https://github.com/michael-denyer/pstack-claude/blob/main/plugins/pstack/skills/teach/SKILL.md) `teach` skill, and `audit-agent-text`, which was written for Fleet. The copied skills are MIT; each of those folders carries its license.

- `manifest.json` is the machine-readable list that `scripts/install-skills.py` reads.

## Skills (4)

| Skill | Source | Category | What it does |
|---|---|---|---|
| [`retro`](retro/SKILL.md) | mattpocock-skills | engineering | Conduct a retrospective on a coding session. |
| [`council`](council/SKILL.md) | council |  | Review or feedback from two delegates, at xhigh effort: Claude Opus 5.5 and GPT 6.1 Sol. Trigger this if the user says 'council'. |
| [`teach-visual`](teach-visual/SKILL.md) | pstack-claude | productivity | Teach a topic, change, or system as one self-contained HTML page built for ADHD readers: short color-coded cards, a step-by-step diagram, real command output, and a focus mode. Use for "teach me X" or "explain X visually". |
| [`audit-agent-text`](audit-agent-text/SKILL.md) | fleet | engineering | Cut a repo's agent-facing text (AGENTS.md, skills, rules, spec docs) down to what earns its context window, then test what is left across Claude, Codex and Grok. |

## Locky

[Locky](LOCKY.md) is Fleet's single-session skill pack, independently maintained after a one-time pstack-claude snapshot. The installer discovers the 71 skills directly in this folder. Use the [Locky catalog](locky-skills.html) to find a skill.
