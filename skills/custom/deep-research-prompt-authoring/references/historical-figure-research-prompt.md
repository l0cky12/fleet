# Historical figure deep-research prompt pattern

Validated 2026-09-08: Francis Marion ("Swamp Fox") research run — 43 tool calls, 8+ authoritative sources, delivered as a 26K Obsidian vault note.

## When this pattern applies

The user provides a historical figure name and optionally a URL (YouTube video, article, etc.). The URL is a LEAD only — never an authoritative source. The deliverable is a professional Markdown note for an Obsidian vault.

## Validated prompt structure

### Role line

"You are a rigorous historical research analyst. Perform deep research on this historical figure and produce one professional Markdown note for my Obsidian vault."

### Research process (do this before writing)

1. **Survey.** Gather facts from at least 5 independent authoritative sources (Britannica, academic sources, museum pages, university collections, peer-reviewed histories, major archives — National Archives, state historical societies, Library of Congress). Encyclopedic sources may support but must not be the sole authority for important claims.
2. **Verify.** Cross-check every date, name, and causal claim across sources. Dates that vary between sources must be reported as varying, never silently averaged.
3. **Resolve conflicts.** Where sources disagree, present both positions with attribution in the Disputed section. Never drop contested material silently.
4. **Write last.** Only write the note after research is complete. No invented details, no speculative reconstruction presented as fact.

### Evidence rules

- **Plain prose** = verified by 2+ independent authoritative sources.
- **`*single-source:*`** = supported by only one authoritative source; keep the claim but tag it.
- **`*disputed:*`** = sources conflict; move detail to the Disputed section, not the main narrative.
- Distinguish established history from legend, later mythologizing (19th-century hagiographic biographies, Romantic-era embellishments, film/TV adaptations).

### Required note structure

Each section must be present. Sections with no content may be omitted with a note.

| Section | Purpose |
|---|---|
| `# [Figure Name]` | Title heading |
| `## Overview` | 2-4 sentence summary: who, why historically important, most known for |
| `## Quick Facts` | Full name, birth/death (including variations), nationality, role(s), known for, era, family/house |
| `## Background` | Origins, upbringing, education, social class, family background, formative experiences. Note where biography is thin or based on later sources. |
| `## Historical Context` | The political, military, social world the figure operated in — what was happening that shaped their actions |
| `## Major Life Events` | Chronological list with dates and significance. Include all verifiable major events. |
| `## Achievements and Contributions` | Major campaigns/works and their effects. State for each whether the effect survived the figure. |
| `## Relevant People` | Each as an Obsidian vault link (`[Name](Name.md)`), one sentence per person. |
| `## Significance` | Why the figure matters — military, cultural, symbolic, historiographical |
| `## Controversies or Criticism` | Neutral, historically grounded tone. Cover slavery, treatment of opponents, atrocities claims, harsh conditions — with sourcing and evidence calibration. |
| `## Historiography and Legacy` | Immediate reception, mythologizing biographies, 19th/20th-century popular memory, film/TV adaptations, modern scholarly reappraisal. |
| `## Common Misconceptions` | Popular myths or errors, each debunked with sourcing. |
| `## Key Dates` | Table or list of key dates with events |
| `## Visual and Reference Links` | Split into: Artworks/Portraits/Images, Famous Documents or Primary Sources, Books and Further Reading, Reliable Websites. All links in Markdown format. |
| `## Related Topics` | Obsidian wiki-links: `[[Related Topic]]` |
| `## Disputed and Unverified` | Every contested or single-source claim, stated with both sides and attribution. Cover: birthplace ambiguities, exaggerated claims, apocryphal stories, composition of forces, physical descriptions. |
| `## Summary Notes` | 5-8 concise takeaways |

**User preference updates (from Sep 2026 Ed Eaton session):**
- No Self-Check section in the final vault note — the research process owns its own verification; the note reader should only see content.
- No video-claims comparison table — verification is inline via evidence labels and the Disputed/Unverified section, never a side-by-side "claim vs verdict" table.
- Prefer `related` in frontmatter (wiki-links to 2-3 existing vault notes like `[[The Vietnam War Explained]]`) over `source_counts` — source counts are implicit in the citations and source appendix. If fewer than 3 qualifying notes exist in the vault, link the ones that qualify and state the shortfall in Limitations. A note qualifies only if it exists on disk AND has real written content (not a stub, not just frontmatter). Never link a note you have not opened and read.

### External link formatting

All external URLs must be in Markdown link format `[Title](url)`. For people references, use Obsidian vault links `[Name](Name.md)`. For artwork, documents, and books, use the most authoritative source page (museum/archive/library catalog, publisher page, Goodreads for books).

### Source hierarchy

1. **Primary sources** (letters, government records, pension files, contemporary newspapers) — the gold standard
2. **Authoritative secondary sources** (museum pages, state historical society, National Park Service, academic monographs, peer-reviewed articles)
3. **Encyclopedic sources** (Britannica, state encyclopedias) — supporting only, never sole authority for important claims
4. **Websites and popular sources** — leads only, never authority for factual claims

### YouTube URL handling

User-supplied YouTube URLs are LEADS — they may contain useful leads or framing but are never authoritative. Note prominently that the URL was not used as a source.

### Legend-vs-history discipline

For figures with significant mythologizing (especially 18th-19th century figures):
- Identify the origin of each legend (who fabricated it, when, why)
- Name the specific biographer/film/adaptation responsible
- Quote the contemporary source that contradicts the legend
- Place legend-origin analysis in Historiography and Legacy, not in the main narrative
- State explicitly what the historical record supports vs what is romanticized

### Controversy handling

For figures with moral controversies (slavery, atrocities, treatment of opponents):
- State the facts neutrally with sourcing; do not sanitize or moralize
- Distinguish between established facts and unsubstantiated allegations
- When a claim is single-source or disputed, label it and move to Disputed section
- Acknowledge the contradiction (e.g., fighting for liberty while owning slaves) as a defining tension

## Validated prompt execution (September 2026)

Executed via a subagent (`delegate_task`) with the full prompt pasted as `context`. The subagent:
- Loaded `web-research` and `grounded-citations` skills
- Made 8 parallel web searches (biography, birthplace, controversies, Weems myth, Disney series, physical description, battle details, etc.)
- Extracted Britannica, South Carolina Encyclopedia, Museum of the American Revolution, American Battlefield Trust, National Park Service, and many more
- Cross-referenced every claim across sources
- Produced the full note with evidence labels, vault links, and self-check completed

### Key execution lessons

- YouTube URLs fail `web_extract` — note this upfront and don't retry
- Historical figure research needs more searches than average (6-10 parallel batches) to cover: biography, specific battles/campaigns, controversies, myth/reception, physical description, and key relationships
- Evidence labeling works well: `single-source:` tags appeared for birthplace ambiguity, slave-trade vote, and the blind Loyalist prisoner story — all properly gated
- The Disputed section is critical for figures with mythologizing; it held 6 separate items in the Marion note
- The full pipeline (prompt authoring → subagent execution → gate → deliver) took ~2 min for prompt authoring + ~4 min for subagent execution

### Reference: the Francis Marion note (for structure example only)

The note produced by this run is at `/home/liam/My Vault/Hermes/Francis Marion.md` (if saved) or can be regenerated from the validated prompt. Its structure is the canonical example of this pattern.
