# Installing Skills from OpenAI/Anthropic-Oriented Repos (e.g. mattpocock/skills)

Repos like `mattpocock/skills` format skills for OpenAI code agents. They do NOT
map 1:1 onto Hermes — three concrete differences bite if you copy blindly.

## 1. `agents/openai.yaml` — drop it
Every skill ships an `agents/openai.yaml` that only defines agent-interface
display metadata:
```yaml
interface:
  display_name: "Teach"
  short_description: "Learn a concept in a guided workspace"
policy:
  allow_implicit_invocation: false
```
Hermes does not read it. Omitting it (copy only `SKILL.md` + companion files)
is correct and keeps the install clean.

## 2. `disable-model-invocation: true` is an OpenAI convention
Many upstream skills set `disable-model-invocation: true` in frontmatter. Hermes
does not enforce this flag. The skill still auto-loads in Hermes based on its
`description` when it already has one, so explicit triggering (`/skill` at the
start of the message, or "use the <name> skill to …") is the reliable path.

## 3. Companion files referenced by RELATIVE links must all be copied
Upstream `SKILL.md` files link companions like `[MISSION-FORMAT.md](./MISSION-FORMAT.md)`.
These live at the skill ROOT, not in `references/`. Copy the whole file set and
keep the same layout — omitting any breaks the skill. Example: `teach` ships
`SKILL.md` + `MISSION-FORMAT.md`, `RESOURCES-FORMAT.md`, `LEARNING-RECORD-FORMAT.md`,
`GLOSSARY-FORMAT.md`.

## Stub + full-skill pairs
Some repos split a concept into a thin wrapper plus the real workflow:
- `grill-me` = "Run a `/grilling` session." (a slash-command stub)
- `grilling` = the actual design-tree interview workflow

The stub's `/grilling` mechanism does not exist in Hermes, so it is redundant
once the full skill is installed. Check whether the target profile already has a
richer adaptation (e.g. a purpose-built `grill-me` for the orchestrator); surface
the conflict to the user rather than clobbering it.

## Verification after manual copy
```bash
hermes --profile <name> skills list --source local | grep <skill-name>
# then confirm enabled + companions resolve:
# (load via skill_view; relative links should resolve from skill root)
```
Skill changes take effect in NEW sessions — tell the user to `/reset` or open a
new chat before testing the skill.

## Desktop-app trigger recap
- Slash command must be the FIRST character of the message (`/teach X`).
- Natural language ("teach me X") also works via description-matching.
- Both usable from the desktop app; no special config needed.
