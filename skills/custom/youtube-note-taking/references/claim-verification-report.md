# Claim Verification Report Format

Use this reference when the note deliverable requires claim-level fact-checking with source citations — typically for long-form documentary, historical, or investigatory YouTube videos (1–4+ hours, high claim density). It defines the report structure *wrapping* the per-claim evidence integrity rules in `claim-source-integrity.md`.

## Verdict Taxonomy

Use these verdicts in the claim table. They are more report-oriented than the academic `Supported/Partly supported` labels in `claim-source-integrity.md` — choose the set that fits the deliverable.

| Verdict | When to use |
|---|---|
| **VERIFIED** | 2+ independent authoritative sources (at least one primary/official) substantially agree with the claim as stated. |
| **PARTIALLY VERIFIED** | The core of the claim is supported but a minor detail (dimension, count, date, name) differs across sources or is slightly overstated/understated. Name the discrepancy. |
| **CONTRADICTED** | Authoritative sources disagree with the claim, or the documentary's assertion conflicts with settled evidence. State both sides. |
| **UNVERIFIABLE** | No accessible reliable evidence can establish or refute the claim. The source may exist but is sealed, private, or behind an access barrier. |
| **SINGLE-SOURCE DEPENDENT** | The claim rests on a single authoritative source (e.g. the authorized biography). Plausible but not cross-verified. Name the source. |
| **BASED ON AUTHENTICATED RECORD** | The claim is supported by direct documentary evidence (transcript excerpt, journal entry, letter) that the video itself presents. Mark as verified-with-caveat if the provenance of the document is itself contested. |

The verdict summary line at the top of the table gives a quick audit: `41 VERIFIED / 0 CONTRADICTED / 1 with source conflicts noted / 4 single-source`.

## Claim Table Schema

| # | Claim (with transcript context) | Verdict | Source(s) | Notes |
|---|---|---|---|---|
| 1 | ... | **VERIFIED** | [Source Title](url); [Source 2](url) (access date) | Brief explanation of what was found, discrepancies, or context |

Rules:
- **Claim column** should include enough transcript context (e.g. "video says X") so the claim is self-contained.
- **Source(s)** must be direct URLs with access dates. Use multiple where available.
- **Notes column** is for nuance: "amount matches but source says N instead of M", "child counts vary 20–28 across sources; video's 25 matches DOJ fire count."

## Report Sections

### 1. Summary (at top of note)

Brief narrative of the video's scope, central thesis, and primary source base (e.g. "primary source is the authorized biography with 75 hours of prison interviews"). Mention video duration, transcript size, and coverage verification method.

### 2. Claim Verification Table

Full table as above. Keep every claim the video makes that is substantive enough to verify. Do not verify editorializing, opinions, or obviously hyperbolic statements.

### 3. Beyond the Video

Context the video missed, downplayed, or didn't have room for. Sections of 2–5 paragraphs each. Examples from confirmed sessions:
- **Legislative aftermath** — AEDPA, federal death penalty, habeas restrictions
- **Forensic reform lineage** — how the FBI lab scandal led to accreditation and hair-analysis exonerations
- **Precursor patterns** — earlier plots targeting the same building, similar ideological lineages
- **Scholarly disputes** — what academics still disagree about
- **Memorial design language** — symbolic details the video glossed

Use `<mark style="background: #bbf7d0">` for key insights (new context, correctives, or the most important synthesis finding).

### 4. Corrections & Disputes

Numbered list of places the video was inaccurate, oversimplified, or where a genuine evidentiary dispute exists. Every entry needs:
- **What the video said**
- **What the sources show**
- **Why (if applicable) the video likely made the error**

Only include genuine issues — not trivia or style preferences.

### 5. Open Questions

What remains genuinely unresolved in public sources. Three to seven bullet items covering:
- Evidentiary disputes (e.g. "did the subject scout the location before the attack?")
- Conspiracy hooks that persist (e.g. "John Doe #2 identity")
- Sealed records that could change understanding
- Contradictory accounts from authoritative sources

Mark these as open — do not attempt to resolve them silently.

## Integrity Checklist

- [ ] Every VERIFIED has 2+ sources or 1 authoritative + 1 corroborating
- [ ] Every PARTIALLY VERIFIED names the specific discrepancy
- [ ] Every CONTRADICTED states both sides with sources
- [ ] Every SINGLE-SOURCE claim names the exact source book/author
- [ ] Corrections entries cite their corrective source
- [ ] Beyond the Video sections have their own source references inline
- [ ] Verdict summary line at top of table matches actual table contents
- [ ] Open Questions are genuinely open, not veiled answers
- [ ] Video duration noted and transcript coverage method stated