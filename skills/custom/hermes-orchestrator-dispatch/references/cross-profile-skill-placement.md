# Placing a skill INTO another profile's skills directory

Validated on this box (2026-08) with a `/learn` request that said "give it to the
right profile". Lesson: when the user wants a new skill delivered to a specialist
profile rather than the current one, the target is a DIFFERENT profile's skills
tree, not the orchestrator's own.

## Key facts / gotchas

- **`skill_manage` cannot do this.** It always writes to the CURRENT profile
  (`~/.hermes/profiles/orchestrator/skills/`). Do not use it for another profile's dir.
- **Write directly with `write_file`** to
  `~/.hermes/profiles/<profile>/skills/<skill-name>/SKILL.md`.
- The **cross-profile soft guard blocks the first write** with
  "Cross-profile write blocked ... belongs to Hermes profile '<p>', but the agent is
  running under profile 'orchestrator'." This is EXPECTED. Because the user explicitly
  asked to give the skill to another profile, retry the identical call with
  `cross_profile=True`. That flag is for explicit user direction — not a default.
- **Discover the real target first**: `ls ~/.hermes/profiles/` (registry names don't
  exist) and read each candidate's `SOUL.md` `## Role`. The platform/infra umbrella
  on this host is `anvil` (owns `infrastructure-as-code`, `containers`, `ci-cd`,
  `devops-review`, `staging-deployment`). A CUPS/print-server or other OS/platform
  setup skill routes there.
- **Match the target profile's conventions.** Anvil's skills tree is FLAT (no category
  subdir) and its frontmatter uses `author: Hephaestus`, `license: MIT`. Mirror the
  local style; still meet Hermes authoring standards (description ≤60 chars, section
  order) because the skill loads in that profile.

## Verification

- The write returns `verified:true`, `resolved_path` under the TARGET profile's dir.
- Read back the file head and confirm the description char count is ≤60
  (`grep '^description:' .../SKILL.md | awk`, or count). In this session I wrote a
  70-char description first, then patched it down to 57 in place with a `patch`
  call with the same `cross_profile=True`.

## Example outcome

`debian-cups-print-server` created at
`/home/liam/.hermes/profiles/anvil/skills/debian-cups-print-server/SKILL.md`,
grounded in Debian Wiki CUPS / Debian Admin Handbook §8.7 / cups.org sharing docs /
Debian 13 manpages (lpadmin, cupsd.conf).
