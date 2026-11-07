# Multi-Note Project Documentation Pack (in `Projects/`)

When the user asks for a written plan/runbook for a large infra project and wants it
organized as an **Obsidian project folder** (not a single guide note), this is the
structure to produce. Confirmed pattern from the Microsoft Entra SMS/voice retirement
migration pack.

## Folder layout

One folder per project under `~/My Vault/Projects/<ProjectName>`. The hub note is
named `Projects/<ProjectName>/<ProjectName>.md`.

```
Projects/<ProjectName>/
  <ProjectName>.md      # hub
  00 - Overview and Decisions.md
  01 - Find Affected Users.md      (read-only discovery step)
  02 - Deploy <Platform>.md        (config guide)
  03 - Enable <Fallback>.md        (fallback/secondary method guide)
  04 - Rollout and Comms.md        (phased rollout + ready-to-send user comms)
  05 - Enforcement and Timeline.md (enforcement, rollback, break-glass, dates)
  06 - Scripts.md                  (consolidated copy-pasteable scripts)
```

Numbered (00–06) sibling names make the order explicit and render predictably.

## Hub note anatomy

- YAML frontmatter per vault convention: `title`, `created`, `type: project`, `status`,
  `quadrant: do`, tag list, `related` wikilinks.
- `## Outcome`, `## Next actions` (checkbox list), `## Notes`, then a `## Folder contents`
  `base` code block that auto-lists sibling files.

`base` folder-contents block (matches the vault's Project Hub template):

```base
filters:
  and:
    - 'file.folder == this.file.folder'
    - 'file.path != this.file.path'
formulas:
  item: file.asLink()
properties:
  formula.item:
    displayName: File
  file.ext:
    displayName: Type
  file.mtime:
    displayName: Updated
views:
  - type: table
    name: Contents
    order:
      - formula.item
      - file.ext
      - file.mtime
```

## Conventions to honor

- **Verbatim filenames.** If an empty project folder already exists (even with a typo /
  non-standard name), reuse it — do not create a differently-named sibling. The user
  refers to it by the existing name.
- **Frontmatter on every note**; `related` wikilinks between pack notes and to existing
  related vault notes (e.g. an existing `security/` plan or the source retirement
  announcement note) so nothing is orphaned.
  - **Hub vs sibling frontmatter differs.** Only the hub uses `type: project`,
    `status: active`, `quadrant: do`. Sibling notes (00–06) use `type: note`,
    `status: draft` and **no** `quadrant`. `created` is quoted `"YYYY-MM-DD"`.
- **`<mark>` tiered highlights** (Critical/Important/Notable) on deadline/blocking facts
  and required actions, legend at top of each file.
- **Two `<mark>` markup variants are both accepted** — follow whichever the task/delegation
  spec names; do not "correct" one into the other:
  - Inline-style: `<mark style="background:#ff6b6b;color:#000">Critical</mark>` (canonical in
    `vault-note-capture`).
  - Class-based: `<mark class="critical">`, `<mark class="important">`,
    `<mark class="notable">` mapping to the same `#ff6b6b` / `#ffd43b` / `#a5d8ff` colors.
  - Both use the same tag-balance check (`<mark[^>]*>` vs `</mark>` regex works for either).
  - When class-based, the legend at the top of each file names the classes.

## Critical pitfall: AGENTS.md allows `.md` ONLY

The vault's `AGENTS.md` restricts new file writes to `.md` (also `.png`, `.base`,
`.excalidraw`). It explicitly disallows `.ps1`, `.json`, `.yaml` *files*. Therefore:

- **Do not try to write `.ps1` / `.json` config files into the vault.**
- Embed every copy-pasteable script and config snippet as **fenced code blocks inside
  markdown notes** (the consolidated `06 - Scripts.md` is the natural home).
- This also matches the user's "copy-pasteable canonical artifacts" preference.

This is a hard boundary, not a preference — honor it even when the user says "give me
the scripts."

## Verification after writing

After a subagent writes the pack, verify on disk (subagent reports are self-reports):
- All expected `.md` files exist (list `Projects/<ProjectName>/`).
- Each file parses frontmatter (`---` ... `---`).
- Wikilinks in `related`/body resolve to notes that actually exist.
- `<mark>` tag balance is even per file.
- No non-.md file was created inside the folder.

## Accuracy rule for Entra/Intune/security content

Same as the umbrella's §2.1: verify against current MS Learn before stating a cmdlet,
policy setting, or Graph route exists. Where unsure, write "(VERIFY against current MS
Learn — <what you're unsure of>)" rather than fabricating. Do not invent cmdlet names
or policy setting names. Graph modules `Microsoft.Graph.Authentication` and
`Microsoft.Graph.Users` and cmdlets like `Connect-MgUser`/`Get-MgUserAuthenticationMethod`
are safe references; flag anything not certain. Correct cmdlet names confirmed this
session: `Connect-MgGraph -Scopes @('User.Read.All','UserAuthenticationMethod.Read.All')`,
`Get-MgGroupMember`, `Get-MgUserAuthenticationMethod -UserId <id> -All` (returns the base
`authenticationMethod` type; discriminate real type via `$_'@odata.type'`, e.g.
`#microsoft.graph.phoneAuthenticationMethod`, `windowsHelloForBusinessAuthenticationMethod`,
`microsoftAuthenticatorAuthenticationMethod`, `fido2AuthenticationMethod`). There is **no**
`Connect-MgUser` cmdlet — that name is wrong.