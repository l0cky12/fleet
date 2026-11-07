---
description: Standard structure for band/music-history research notes in the Obsidian vault, modeled on The Germs, Black Flag, and The Misfits notes.
---

# Band/Artist Research Note — Structure Reference

Use this template when writing band/artist/music-history research notes to the vault at `~/My Vault/Hermes/`. This is a specific variant of the vault-note-capture biographical note pattern, tailored for music documentaries where the YouTube video is a lead source and authoritative Wikipedia/article sources provide the fact base.

## Frontmatter

```yaml
---
tags:
  - youtube
  - research
  - music-history
  - punk
  - band-name-slug
source: <YouTube URL>
creator: <Channel Name>
date: <YYYY-MM-DD>
highlight_tiers:
  - Tier 1 — Critical
  - Tier 2 — Important
  - Tier 3 — Notable
---
```

## Legend line (below title)

```markdown
> **Legend:** <mark style="background:#ff6b6b;color:#000">Critical</mark> · <mark style="background:#ffd43b;color:#000">Important</mark> · <mark style="background:#a5d8ff;color:#000">Notable</mark>
```

## Source attribution line (below legend)

A single italic paragraph stating: the video used (title, channel, date, runtime), which sources were used for cross-verification, and a note about single-source/disputed claims.

## Standard sections

### Overview
- Years active, genre, location, classic lineup, key albums, label, legacy/influence
- The defining facts a reader must know at a glance
- The video's framing/thesis, if notable

### Formation Story
- How and when the band formed, original members, name origin, first shows
- Early scene context (venue bans, aliases, DIY label origins)

### Members

One subsection per significant member, ordered by role/tenure:

**`### Member Name (born/died) — instrument`**

Key facts per member:
- Birth/death dates, full name, origin location [verified: Wikipedia]
- How they joined, years of tenure
- Notable contributions, signature songs, playing style
- Post-band career and later life/death
- Notable quotes or anecdotes from the video
- For shared members (played in multiple bands the vault has notes for), include `[[Obsidian wiki link]]` cross-references

Every factual claim gets an inline verification label:
- `[verified: Wikipedia]` — confirmed by the authoritative source
- `[video, single-source]` — from the video only, not independently confirmed
- `[sources conflict: X says A, but Y says B]` — irreconcilable disagreement

### The Music / Discography
- Key releases in chronological order, with significance ("first hardcore punk album", "the sludge turn", "commercial breakthrough")
- Singles, EPs, live records, compilations
- Musical evolution across eras
- Influence on other genres

### Downfall / Aftermath
- How and why the band ended (breakup, death, legal dispute)
- Post-band careers of members
- Reunions, legal fights over the name, current status

### Key Sources

```
- Video: "Title" — Channel Name (YouTube, YYYY-MM-DD)
- Book: Author, *Title* (Year)
- Wikipedia: Band name, individual member articles
- Documentary: *Title* (Year)
```

### Related

```markdown
- [[Other Band]] — connection note (shared members, same scene, same documentary)
- [[Related Topic]]
```

Every band note should link to other bands in the vault that share members (e.g. Robo and Dez Cadena in both Black Flag and Misfits).

## Cross-note consistency rule

When a musician played in two bands the vault now has notes for, ensure the facts (birth dates, tenure years, death dates) agree across both notes. If the research for a new note corrects an earlier note's detail, patch the earlier note. The Misfits note corrected Robo's second Misfits stint from "~2003–2010" to "2005–2010" and Dez Cadena's Misfits tenure from "2001–2007" to "2001–2015" in the Black Flag note.
