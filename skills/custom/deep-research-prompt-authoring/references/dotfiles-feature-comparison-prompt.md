# Dotfiles feature-comparison prompt pattern

## Class definition

A research prompt whose subject is **compare reference system X's desktop features against an existing dotfiles repo**, producing a gap analysis and generic implementation recommendations that say nothing about the reference system.

The user says "grill me on building a prompt from scratch to look at <URL> and see what features it has and what features in my dotfiles — when you say which feature/UI should add, make the feature/setup generic and do not say anything about [source] so I can set up on my system."

Instances: Omarchy.org features vs fhlkfds/dotfiles (2026-09-10).

## Distinct from other prompt classes

| Class | Source | Generic requirement | Output | 
|---|---|---|---|
| Community feature inventory | Community posts (subreddit/forum) | No — attributes to post authors | Ranked gap list with per-feature attribution |
| **Dotfiles feature comparison** | Single known system (distro, tool, repo) | YES — prompt must say nothing about the source system | Gap analysis + generic implementation recommendations |
| Product spec sheet | Prior-art repos + docs | No — attributes by name | Per-feature mechanism spec + threat model |

## Grill-me gate decisions (ask one at a time, recommended answer first)

1. **Deliverable split**: (a) compare only — produce a gap analysis report, (b) compare + implement missing features directly + open a PR, (c) compare + implement only the top N features you approve (two-phase: report → you pick → implement). **Recommend (c)** — a full comparison of a 40k-star system against dotfiles can surface 30+ gaps; unapproved bulk porting is wasteful.

2. **"Generic" requirement**: (a) just don't mention the source by name, (b) no branding/credits — feature implemented natively in the user's own stack conventions, (c) both. **Recommend (c)** — implemented as if it were always part of the user's dotfiles, with zero trace of the reference system.

3. **Scope of stacks to compare**: The user will name the stacks (e.g. "quickshell, hypr, kitty, zsh, etc"). Confirm the list explicitly: bar/panels/QML features, keybinds/autostart/window rules/idle/lock, terminal config, prompt/plugins/functions, menus, modes, clipboard, notifications, screen capture, etc. Also confirm whether other repo areas (ai/, browser/, greeter/, security/, wallpaper/) are in scope. **Recommend**: include everything except what the user specifically excludes.

4. **Excluded categories**: Infrastructure/distro features (installer, update system, CLI tools, system snapshots, plugin marketplace, distro-branding) are typically excluded — only desktop features (the kind implemented in configs/scripts/QML) are in scope. **Recommend**: get a flat confirmation of the full exclusion list.

5. **Feature fit filter**: Some reference system features the user already has in different form (clipboard history, reminders, dictation, screenshots, Windows VM, gaming VM, web apps). The prompt should (a) skip already-covered features marking them "already covered — here's where", (b) also flag "you have it but the reference system's version is better/different" with a recommendation, or (c) both a and b. **Recommend (c)** — the "yours is different" notes are where the real value is for the user.

6. **Research access**: Pre-fetch the reference system's feature list and embed it in the prompt (self-contained, no network dependency for the researcher), or instruct the agent to fetch it itself (uncertain access). **Recommend**: pre-fetch and embed — one less dependency that could break mid-execution.

## Essential structure blocks

### GENERIC REQUIREMENT (the key differentiator)

The prompt body must NEVER mention the reference system by name. The researcher is told to:
- "Explore the system/website at <URL> to discover its desktop features"
- "Do NOT include anything that identifies the source of these ideas"
- "Implementation sections must be written generically: 'how to add a centered QR overlay to your wifi panel' — never 'add Omarchy's QR widget'"

This is enforced at three levels:
1. In the prompt's role/scope section: "You are researching a reference system for ideas. Your output will never name it."
2. In every implementation recommendation: use feature-name only ("centered QR overlay", "dock with smart autohide", "network speed test in panel"), never a product name.
3. In the final self-check: "Confirm no reference to the source system appears anywhere in the output."

### EXISTING CONFIG INVENTORY block

Embed as established facts. Organized by stack (quickshell QML modules, hypr keybinds, kitty.conf, zsh config, etc.) with filenames. The researcher must match or exclude every feature against this inventory.

Use `ls` / `search_files` to build the inventory before authoring the prompt. For a quickshell setup, list every `.qml` file. For keybinds, extract every binding group from `keybindings.lua`.

Also list deliberate exclusions: categories the user doesn't want ported (installer, CLI, system snapshots, update system, plugin marketplace, distro-branding).

### SOURCE RESEARCH phase

- Single URL or manual is the lead. Extract every feature described in the manual pages.
- Per feature: name, one-line description, UI/UX pattern, mechanism (shell tool, QML panel, keybinding, script, plugin).
- Manual sections correspond to features. The researcher must exhaust the manual — not just the landing page.
- Features without a clear mechanism are marginal; note them as UNVERIFIED or aspirational.
- Infrastructure features (installer, CLI, system snapshots, update system, plugin marketplace, ISO) go to an EXCLUDED section. Only desktop features (the kind in configs/scripts/QML/keybinds) proceed to comparison.

### COMPARISON phase

- Map every source feature against the user's EXISTING CONFIG INVENTORY + exclusions.
- Three buckets: **Already covered** (user has it, possibly with a different implementation), **Gap** (user doesn't have it at all, or has a significantly weaker version), **Excluded** (infra/distro features, or user said skip).
- For Already-covered: note what the user's version does differently. That's the value.
- For Gaps: describe the feature generically (no source reference), rate by difficulty (Easy/Moderate/Hard).

### GENERIC IMPLEMENTATION RECOMMENDATIONS block

- For each Gap: write one paragraph labeled "How to add [feature]" — generic, no source attribution.
- Implementation in the user's own stack conventions. If it's a QML panel, say "add a new QML component in quickshell/.config/quickshell/". If it's a keybinding, say "add a bind() line in hypr/.config/hypr/conf/keybindings.lua". If it's a script, say "add a script in hypr/.config/hypr/scripts/".
- Do NOT write code blocks or full implementations — the report is a WHAT + WHERE + HOW generally, not the code itself.
- Precede the block with a header: "Implementation notes (no reference to source system, no brand names)."

### Required report sections (in order)

1. **Overview** — total features found, gaps identified, already-covered confirmed
2. **Evidence Legend**
3. **Top Recommendations** — ranked gap list (value-to-effort), each with: feature name (generic), what it does, difficulty, value note, one-paragraph "how to add" in the user's own conventions
4. **Already Covered** — features the user already has, with a note on the difference
5. **Excluded Features** — infra/distro features intentionally skipped (confirms exclusion was applied)
6. **Limitations** — features that couldn't be verified, manual pages that were too vague
7. **Sources Appendix** — URL + manual section for each feature
8. **Self-Check** — no source system name anywhere in output; every gap has a generic implementation note; exclusions are clean

### Evidence labels specific to this class

- Plain claim = feature confirmed in the source manual AND has a clear mechanism.
- `⚠ aspirational` = described on the source site but no implementation detail available.
- `✓ already covered` = the user's own setup has this (with location).
- `EXCLUDED` = infra/distro features, installer, CLI, etc.

## Pre-fetch protocol

Before authoring the prompt, fetch the source system's feature list yourself:

```
web_extract("https://<source-site>")
web_extract("https://github.com/<org>/<repo>/wiki")  # manual index
# For each relevant manual page:
web_extract("https://github.com/<org>/<repo>/blob/<branch>/manual/<page>.md")
```

Embed the extracted feature list into the prompt's body as a `## SOURCE FEATURE INVENTORY` block — the researcher gets it as established fact and never needs network access to the source.

Also fetch the EXISTING CONFIG INVENTORY from the user's dotfiles repo in the same pre-fetch phase: `ls` the relevant config dirs, `grep` for keybinding groups, count QML files.

## Pitfalls

- **The generic requirement is three-layered, not one.** The prompt body must never name the source. The researcher must never name it in output. The implementation recommendations must describe the feature only (e.g. "centered QR screen overlay"), never its origin. All three must be enforced independently, or one layer slips through.
- **Manual features vary dramatically in verifiability.** A manual page that says "clipboard history" with a screenshot is not the same evidence as one showing config commands. Tag aspirational features separately.
- **Infrastructure features bleed into the manual.** The Omarchy manual has pages for system snapshots, dual-boot install, unattended installs, updates — all infra, all excluded. State exclusions as a named block, not just a sentence.
- **The user says "switch feature UI should add to make the feature or setup generic"** — this means: when the comparison identifies a feature, the prompt must describe how to add it to the user's setup using the user's existing stack tools (quickshell, lmenu, hypr binds, notificationctl, etc.), not using the reference system's mechanism. The mechanism is generic by being natively in the user's conventions.
- **Pre-fetch timing matters.** Fetch the source manual AND the user's dotfiles inventory in the same pre-fetch phase so the prompt is self-contained. Missing either forces the researcher to network-access, which may fail in sandboxed environments.