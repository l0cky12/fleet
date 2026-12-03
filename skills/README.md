# Skills catalog

Each folder here is one skill, copied from [mattpocock/skills](https://github.com/mattpocock/skills), except `council`, which comes from [fhlkfds/ai-skills](https://github.com/fhlkfds/ai-skills/tree/main/skills/council) (adapted from Theo Browne's [tstack](https://github.com/t3dotgg/tstack)) and adds Grok as a third member, and `sol-loop`, also from [fhlkfds/ai-skills](https://github.com/fhlkfds/ai-skills/tree/main/skills/sol-loop), except `correct`, `figure-it-out` and `interrogate`, which come from [cursor/plugins](https://github.com/cursor/plugins/tree/main/pstack/skills) (the full pstack versions; Locky has shorter ones of its own), and `no-slop-ui`, which is written in-house, and `teach-visual`, which is adapted from the [pstack-claude](https://github.com/michael-denyer/pstack-claude/blob/main/plugins/pstack/skills/teach/SKILL.md) `teach` skill. All are MIT; each skill folder carries its license.

- `manifest.json` is the machine-readable list that `scripts/install-skills.py` reads.

## Skills (13)

| Skill | Source | Category | What it does |
|---|---|---|---|
| [`ask-matt`](ask-matt/SKILL.md) | mattpocock-skills | engineering | Ask which skill or flow fits your situation. A router over the skills in this repo. |
| [`grill-with-docs`](grill-with-docs/SKILL.md) | mattpocock-skills | engineering | A relentless interview to sharpen a plan or design, which also creates docs (ADR's and glossary) as we go. |
| [`retro`](retro/SKILL.md) | mattpocock-skills | engineering | Conduct a retrospective on a coding session. |
| [`grill-me`](grill-me/SKILL.md) | mattpocock-skills | productivity | A relentless interview to sharpen a plan or design. |
| [`grilling`](grilling/SKILL.md) | mattpocock-skills | productivity | Grill the user relentlessly about a plan, decision, or idea. Use when the user wants to stress-test their thinking, or uses any 'grill' t... |
| [`handoff`](handoff/SKILL.md) | mattpocock-skills | productivity | Compact the current conversation into a handoff document for another agent to pick up. |
| [`council`](council/SKILL.md) | council |  | Review or feedback from three delegates, at xhigh effort: the newest Claude Opus, the newest GPT Sol, and Grok 4.6. Trigger this if the user says 'council'. |
| [`correct`](correct/SKILL.md) | cursor-plugins | engineering | Find the mistakes agents keep repeating in this repo and make each one impossible, using architecture first, then types, lints, and tests, with docs last. Use for /correct. |
| [`figure-it-out`](figure-it-out/SKILL.md) | cursor-plugins | engineering | Design an auditable playbook when no narrower one fits: a large migration, a multi-part change, or work a human reviews later. Use for /figure-it-out or 'figure it out'. |
| [`interrogate`](interrogate/SKILL.md) | cursor-plugins | engineering | Adversaries try to break a change or design, and only findings proven by a run survive. Use for "interrogate" or "adversarial review". |
| [`sol-loop`](sol-loop/SKILL.md) | ai-skills |  | Have Codex review your change in rounds, with Grok and then a stronger Claude model as fallbacks. Use when the user says "sol loop". |
| [`no-slop-ui`](no-slop-ui/SKILL.md) | fleet | design | Build or restyle any UI without the AI-generated look: banned tells, type, color, layout, copy, and DESIGN.md rules, worked in passes with a screenshot critique. Use when building or restyling a screen. |
| [`teach-visual`](teach-visual/SKILL.md) | pstack-claude | productivity | Teach a topic, change, or system as one self-contained HTML page built for ADHD readers: short color-coded cards, a step-by-step diagram, real command output, and a focus mode. Use for "teach me X" or "explain X visually". |

## Locky

[Locky](locky/README.md) is Fleet's single-session skill pack, independently maintained after a one-time pstack-claude snapshot. Use the [Locky catalog](locky/locky-skills.html) to find a skill.
