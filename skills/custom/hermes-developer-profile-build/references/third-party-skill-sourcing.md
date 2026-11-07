# Sourcing third-party skills into a new profile (safety-gated)

When a profile build spec includes a skill from an external source (a GitHub
repo / marketplace), apply this verification gate BEFORE writing it into the
profile's `skills/<name>/SKILL.md`. Don't copy blind; the new profile inherits
whatever you install.

## Decision: which extra skills go in

Grill first — the user often wants two or three "fun / efficiency" skills on top
of the role's core set. Confirm the exact library skill names before locking the
spec (they can arrive garbled, e.g. "cavaman" -> `caveman`, "ponytail" ->
`petdex` OR a real repo — confirm, don't guess). Ask the user for the repo URL if
the name is ambiguous.

## Safety/security verification checklist (run before approve)

For an external skill repo, verify with the GitHub CLI:

```
gh repo view <owner>/<repo>            # description, what it is
gh api repos/<owner>/<repo>/license --jq '.license.spdx_id'    # license
gh api repos/<owner>/<repo> --jq '{stars,forks,open_issues,pushed,archived,license}'
gh api repos/<owner>/<repo>/git/trees/main?recursive=1 --jq '.tree[].path'  # structure
gh api repos/<owner>/<repo>/readme --jq '.content' | base64 -d    # README (how it integrates)
```

Judge:
- **License** must be permissive (MIT/Apache preferred), repo actively pushed
  (not archived/stale), reasonable popularity (stars/forks), not a code-exec
  surprise.
- **Crucial distinction — "skill" vs "plugin + hooks":** many popular agent
  skills ship a pure **ruleset** (prose prompt in `.agents/rules/*.md` and in
  Hermes-native `.openclaw/skills/<name>/SKILL.md` YAML-frontmatter files) PLUS
  optional **lifecycle hooks** (Node `.mjs` scripts for Claude Code / Codex that
  run on every prompt). For a Hermes profile, install ONLY the SKILL.md ruleset
  and explicitly tell the builder **not** to install/run the hooks. The repo's
  `rules/` and `.openclaw/skills/` content is inert text — no code executes on
  load.
- Verify the raw SKILL.md resolves before dispatch:
  `curl -s -o /dev/null -w "%{http_code}" https://raw.githubusercontent.com/<owner>/<repo>/main/.openclaw/skills/<name>/SKILL.md` -> 200.
- The author's self-reported benchmark claims only affect usefulness, not
  safety — call that out, don't treat it as a safety green light.

## Write it into the build-task spec

In the spec's Skills section, for each external skill state:
- source path (local library skill to reuse, or the raw GitHub URL),
- that it must be fetched/copied with the **same YAML frontmatter**,
- "install the SKILL.md content ONLY; do NOT install/run the repo's lifecycle
  hooks," and
- which core role rule it serves (so the builder understands the fit).

## Reuse over reinvent (applies to every skill)

Prefer copying a proven existing skill (e.g. `claude-code` from a sibling
profile's `skills/` dir, or `caveman` from the orchestrator library) over
authoring it fresh. The build-task pattern rule: "reusing an existing proven
skill beats reinventing it in the spec."

## Worked example — ponytail (Aug 2026)

- Repo `DietrichGebert/ponytail`, MIT, ~97.5k stars, 5.3k forks, actively pushed.
- Pure behavioral ruleset ("lazy senior dev" ladder: YAGNI -> reuse -> stdlib ->
  native -> installed dep -> one line -> minimum). Aligns with a DevOps
  agent's "avoid unnecessary infrastructure/dependencies" rule.
- Ships Node lifecycle hooks for Claude Code/Codex — for the Hermes profile we
  install only `skills/ponytail/SKILL.md` from
  `https://raw.githubusercontent.com/DietrichGebert/ponytail/main/.openclaw/skills/ponytail/SKILL.md`
  (HTTP 200), no hooks.
- CI shows `action_required` (not failing) — irrelevant to safety; flag the
  self-reported benchmark as conditional.
