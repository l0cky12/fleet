# Community feature-inventory prompt pattern

## Class definition

A deep-research prompt whose subject is **what features does community X build with tool Y**, sourced from a community showcase (subreddit, forum, gallery), verified in linked repositories, and ranked as a gap analysis against an existing personal config.

Instances: Quickshell features from r/unixporn (2026-09-03).

## Distinct from other prompt classes

| Class | Source type | Verification | Output format |
|---|---|---|---|
| SOUL.md research | Official docs + GitHub | Framework source | Writing outline |
| Infrastructure guide | Vendor docs + Microsoft Learn | Console screenshots | Ordered deployment sections |
| Product spec sheet | Prior-art repos + docs | Project source code | Per-feature spec + threat model |
| **Community feature inventory** | Subreddit / forum posts | Dotfiles / config repos | Ranked gap list vs inventory |

## Grill-me gate decisions (ask one at a time, recommended answer first)

1. **Deliverable boundary**: prompt only (copies elsewhere) vs prompt + run here. Recommend prompt only.
2. **Source hierarchy**: community primary + repo verification vs community-only. Recommend Reddit primary + GitHub verification (screenshots alone are not evidence).
3. **Output format**: ranked gap list (what's new) vs full catalog of everything found. Recommend ranked gap list — a full catalog repeats the existing inventory.
4. **Scope**: widgets/panels + functional integrations only vs includes visual polish. Recommend exclude pure visual polish (animations, blur, rounding) — those produce noise.
5. **Length limit**: no hard limit with anti-padding rule vs word ceiling. Recommend no hard limit — matches user's established preference.

## Essential structure blocks

### EXISTING CONFIG INVENTORY block
Embed as established facts. List every feature/module the user already has, organized by component, with QML filenames. The researcher must exclude any feature matching this list. Also list companion tools outside the target shell. Add a deliberate-exclusions section for categories to skip (e.g. "pure visual polish", "full shell replacements of tools already in use").

### Source phase
- The community platform is the lead source, code repositories are the evidence source.
- Search method: platform search (site:reddit.com/r/unixporn quickshell), top-sort by past year.
- Extract per LEAD: post title, date, permalink, linked repo URLs.
- No-dotfiles-link posts are UNVERIFIED. Comment threads may contain the repo.
- Instruction: exhaust the source — don't stop at 3-5 leads.

### Verification phase
- Fetch each linked repo. Search for the tool's import patterns (for Quickshell: Quickshell, Quickshell.Services.Pipewire, etc.).
- Feature exists only when confirmed in actual QML code — not README, not screenshots, not config comments.
- Record per feature: name, one-line description, modules/services used, repo URL + permalink, post URL, license, last-activity date.

### Gap analysis phase
- Compare every verified feature against the config inventory + deliberate exclusions.
- Rate each gap by difficulty (Easy / Moderate / Hard) with a one-line reason and a value note (what it adds to daily use).

### Ranking
- Rank by value-to-effort (highest value + lowest effort first). Group ties.
- No padding. Every line earns its place.

### Evidence labels specific to this class
- Plain claim = verified in BOTH the community post AND the repo code.
- `⚠ single-source` = appears in only one repo/lead combination.
- Disputed and Unverifiable section for claims that couldn't be verified or contradict.

### Required report sections (in order)
1. Overview and Method Recap — total leads, verified features, gaps identified
2. Evidence Legend
3. Top Recommendations — ranked gap list with full schema + difficulty + value
4. Honorable Mentions — verified but lower-ranked features
5. Features Already Covered — overlapped features (one line each, confirms exclusion was applied)
6. Disputed and Unverifiable
7. Limitations — repos moved/deleted, age limits, private repos
8. Sources Appendix — every post URL + repo URL with access dates
9. Self-Check — every entry has post URL + repo URL + evidence label; zero exclusion features present; labels consistent; disputed surfaced

### Tone constraints
- No implementation suggestions, no code blocks with example QML, no how-to advice. The report tells the user WHAT exists and WHERE, not how to build it.
- Precise plain language. No hype, no em dashes, no marketing.

## Pitfalls

- The timing of grill questions matters: answering 'output format' before 'deliverable boundary' changes what the ranked list means (a one-shot vs a shareable document).
- The config inventory must be exhaustive enough that the researcher can confidently exclude. ~90 QML files mean a full `ls` of the config dir is justified before authoring the prompt.
- If the user uses both rofi and wofi, note both as companions — the researcher might otherwise recommend replacing one with the other.
- 'Visual polish' exclusions must be stated explicitly in the prompt body, not just implied by the grill answer — researchers don't infer intent.
- The 'features already covered' section is important to include even though it's empty for the gap list — it confirms to the reader that the exclusion was done correctly.
- When the prompt references a community site (reddit.com), provide the exact search URL pattern: `site:reddit.com/r/unixporn quickshell`.
