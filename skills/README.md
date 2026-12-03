# Skills catalog

Each folder here is one skill, copied from [mattpocock/skills](https://github.com/mattpocock/skills), except `council`, which comes from [fhlkfds/ai-skills](https://github.com/fhlkfds/ai-skills/tree/main/skills/council) (adapted from Theo Browne's [tstack](https://github.com/t3dotgg/tstack)) and adds Grok as a third member, and `sol-loop`, also from [fhlkfds/ai-skills](https://github.com/fhlkfds/ai-skills/tree/main/skills/sol-loop), and `teach-visual`, which is adapted from the [pstack-claude](https://github.com/michael-denyer/pstack-claude/blob/main/plugins/pstack/skills/teach/SKILL.md) `teach` skill. All are MIT; each skill folder carries its license.

- `manifest.json` is the machine-readable list that `scripts/install-skills.py` reads.

## Skills (5)

| Skill | Source | Category | What it does |
|---|---|---|---|
| [`retro`](retro/SKILL.md) | mattpocock-skills | engineering | Conduct a retrospective on a coding session. |
| [`council`](council/SKILL.md) | council |  | Review or feedback from three delegates, at xhigh effort: the newest Claude Opus, the newest GPT Sol, and Grok 4.6. Trigger this if the user says 'council'. |
| [`sol-loop`](sol-loop/SKILL.md) | ai-skills |  | Have Codex review your change in rounds, with Grok and then a stronger Claude model as fallbacks. Use when the user says "sol loop". |
| [`teach-visual`](teach-visual/SKILL.md) | pstack-claude | productivity | Teach a topic, change, or system as one self-contained HTML page built for ADHD readers: short color-coded cards, a step-by-step diagram, real command output, and a focus mode. Use for "teach me X" or "explain X visually". |

## Locky

[Locky](LOCKY.md) is Fleet's single-session fork of pstack, used instead of the full pstack plugin to save tokens. Its 69 skills sit in this folder next to the ones above, and they are not listed in `manifest.json`; the installer picks them up from their `SKILL.md` files. Use the [Locky catalog](locky-skills.html) to find a skill.
