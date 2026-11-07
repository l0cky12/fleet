---
name: youtube-note-taking
description: Extract YouTube content into structured Obsidian notes.
---

# YouTube Note-Taking

Extract YouTube video metadata and transcript, then write structured Obsidian-formatted notes to the user's vault.

## When to Use

The user provides a YouTube URL and asks you to:
- Take notes from a video
- Summarize a video into their vault
- Extract key points, workflows, or steps from a video
- Save structured content about a video's topic

## Workflow

### 1. Extract video metadata

**Primary method — yt-dlp (most reliable):**

yt-dlp's `--dump-single-json` returns structured metadata (title, channel, description, chapters, caption track info) in one call. Avoids HTML scraping:

```bash
yt-dlp --skip-download --no-playlist --dump-single-json \
  "https://www.youtube.com/watch?v=VIDEO_ID" > /tmp/yt-video.info.json
```

Then parse with Python:
```python
import json, re, html
d = json.load(open('/tmp/yt-video.info.json'))
title   = d.get('title')
channel = d.get('channel')
date    = d.get('upload_date')       # YYYYMMDD
desc    = d.get('description')
chapters = d.get('chapters') or []   # list of {"title":..., "start_time":...}
subs    = d.get('subtitles', {})
auto    = d.get('automatic_captions', {})
# Available English captions keys:
en_keys = [k for k in subs if k.startswith('en')] + [k for k in auto if k.startswith('en')]
```

Un-escape newlines in the description (`\\n` → newlines) if extracted from JSON.

**Check if yt-dlp is installed** — try `which yt-dlp` or `command -v yt-dlp` first. If unavailable, create a venv and install (see section 2). The key difference: yt-dlp always works for subtitle extraction regardless of web-extraction backend, so prefer it for the metadata+transcript pair.

**Fallback — `web_extract` (alternative, backend-dependent):**

Some Hermes setups have a web-extraction backend that can fetch YouTube pages directly. Try when yt-dlp fails:

```text
web_extract(urls=["https://www.youtube.com/watch?v=VIDEO_ID"])
```

The result may contain `<title>`, description, and chapter list. Backend capabilities vary — if web_extract returns no content or a search-only result, fall through to the next method.

**Last resort — curl + Python regex (when both yt-dlp and web_extract fail):**

```bash
curl -sL "https://www.youtube.com/watch?v=VIDEO_ID" -A "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"
```

Parse the embedded player JSON for title, author, shortDescription, and shortDescription captionTracks (see regex patterns in earlier versions of this skill).

### 1a. Decision: Research documentary vs Transcript-required content

Not every YouTube video needs full transcript extraction. **Research documentaries, band histories, biographical content, and topic overviews** are often best treated as a *lead source* — the video provides framing, context, and a narrative arc, but the factual payload comes from authoritative sources (Wikipedia, official bios, archival pages), not the video's ASR transcript.

**Choose the Transcript path** when:
- The video is a tutorial, guide, workflow, or step-by-step (the commands/configs/steps ARE the deliverables)
- The user explicitly asks for transcript extraction
- The video contains detailed technical specifications, data tables, or primary-source quotations

**Choose the Delegation path** when:
- The video is a documentary, biography, band/artist history, or historical overview
- The video is a secondary-source analysis or opinion piece (e.g. a music documentary YouTube channel)
- The user provides a YouTube URL and says "research this band/artist/topic" without requesting transcript extraction specifically
- Transcript extraction failed or returned only auto-generated ASR captions (error-prone for content with multiple speakers, music, and ambient sound)

**Delegation path workflow:**

1. **Extract only metadata** (title, channel, publish date) using the extraction method in step 1 — this populates `source:` and `creator:` in the vault frontmatter.
2. **Identify the subject** (the band, artist, topic) and the YouTube URL.
3. **Delegate deep research** via `delegate_task` with a self-contained contract that treats the video as a secondary source. The contract must include:
   - The YouTube URL and its metadata (title, channel, date) as source attribution
   - The reference note format (see `vault-note-capture` skill and `references/band-research-note.md`) — source verification tags like `[verified: Wikipedia]`, `[video, single-source]`
   - An `output_schema` specifying the required sections (e.g. band_overview, formation_story, members, discography_and_music, downfall_and_aftermath, key_sources, related_links)
   - Cross-verification instructions: verify each named person/entity against their OWN authoritative article, not just the parent topic (per-entity verification, section 3b below)
   - The user's verification labeling convention: `[verified: SourceName]` / `[video, single-source]` / `[sources conflict]`
4. **Synthesize the vault note** from the accepted research findings, following `vault-note-capture` for formatting and the band/artist note structure in `references/band-research-note.md`. The final note cites the video URL as one source and authoritative sources as the verifying sources.
5. **Cross-check against sibling notes**: if the subject shared members/entities with another topic already in the vault, verify the facts agree across notes. If the research corrects an earlier note, patch it.

### 2. Get the transcript

**Check if yt-dlp is available on PATH first:**

```bash
command -v yt-dlp && YTDLP=yt-dlp || { python3 -m venv /tmp/ytvenv; /tmp/ytvenv/bin/pip install yt-dlp; YTDLP=/tmp/ytvenv/bin/yt-dlp; }
```

This sets `$YTDLP` to the installed binary or falls back to a fresh venv (the venv fallback is for systems without yt-dlp pre-installed; do not go straight to venv).

Download English auto-generated subtitles without downloading video (VTT format):

```bash
# Use the YTDLP variable set above
"$YTDLP" --write-auto-subs --sub-langs 'en' --sub-format vtt --skip-download --no-playlist -o "/tmp/yt-video.%(ext)s" "https://www.youtube.com/watch?v=VIDEO_ID"
```

Use a specific language code like `en` or `en-orig` (not the wildcard `en.*`) — the wildcard triggers 429 rate limits by hitting multiple endpoints simultaneously.

Do **not** infer transcript type from the output filename. `yt-dlp` can emit multiple English artifacts—for example, translated/generated tracks plus a manually supplied `English - Default` track. Retrieve metadata separately and determine the type/language from its `subtitles` and `automatic_captions` objects:

```bash
"$YTDLP" --skip-download --no-playlist --dump-single-json \
  "https://www.youtube.com/watch?v=VIDEO_ID" > /tmp/yt-video.info.json
```

- A track under `automatic_captions` is **Auto-generated**.
- A track under `subtitles` is **Manual**, unless its metadata explicitly states otherwise.
- `Kind: captions` / `Language: en` in a VTT header confirms caption format/language, but not whether the track was automatic; use metadata for that distinction.

Before treating a subtitle as a complete usable transcript, verify all of the following against metadata `duration`:

1. The chosen VTT exists and is nonempty.
2. It has parsed timestamp cues and meaningful text.
3. Its first/last cue span substantially covers the full duration. A small terminal gap is acceptable only when the remaining content is end-card/trailing music; disclose the exact gap.
4. Its track type and language are recorded from actual metadata.

If no subtitle passes these checks, stop substantive analysis. Return an access-failure report with exact `yt-dlp` command(s), exit/results, and incomplete/missing coverage; request a transcript, subtitle file, audio, or accessible video copy. Do not use previews, snippets, comments, or secondary summaries as a substitute.

### 3. Clean the VTT transcript

YouTube auto-captions (ASR) produce overlapping VTT segments where the same text repeats across cue boundaries. The VTT also has timestamps, positioning metadata, and rich tags (`<c>`, `<00:00:00.000>`) that need stripping.

**Use this Python script** (also saved as `references/vtt-cleanup-script.md`):

```python
import re

with open('/tmp/yt-video.en.vtt') as f:
    data = f.read()

lines = data.split('\n')
text_lines = []
seen = set()
for line in lines:
    line = line.strip()
    if not line or line.startswith('WEBVTT') or line.startswith('Kind:') or line.startswith('Language:'):
        continue
    if re.match(r'^\d{2}:\d{2}:\d{2}\.\d+', line):
        continue
    line = re.sub(r'<[^>]+>', '', line)
    line = line.strip()
    if line and line not in seen:
        text_lines.append(line)
        seen.add(line)

cleaned = '\n'.join(text_lines)
print(cleaned)
```

> **Key detail**: Use a `seen` set to deduplicate — auto-captions repeat identical text across overlapping VTT segments. This removes duplicates while preserving word order.

### 4. Write vault notes with tiered highlighting

### 3b. Per-Entity Verification for Biographical Content

When the video covers multiple people, band members, or historical figures (biographical documentaries, band histories, event breakdowns), run a **per-entity verification pass** between cleaning the transcript and writing the note. See `vault-note-capture`'s Per-Entity Verification and Inline Verification Labeling sections for the full technique.

1. List each named person/entity that is a major subject of the note.
2. Identify individual authoritative sources per entity (Wikipedia pages, official bios, academic entries) — not just the parent topic.
3. Fetch each entity's source separately.
4. Compare the video's claims against each entity's own authoritative source. A claim about Member A is checked against Member A's article, not the band's article.
5. Label each claim inline (`[verified: Wikipedia]`, `[single-source from video]`, `[sources conflict…]`) per the vault-note-capture labeling schema.

This step prevents the common failure of treating a single parent article (e.g. "The Band") as sufficient verification for individual member biographies.

### 4. Write vault notes with tiered highlighting

Write the note using the **`vault-note-capture`** class-level skill format. Load that skill for the full specification:
- Inline `<mark>` highlight tags with hex colors (NOT Obsidian callouts)
- Phrase-level (not section-level) highlighting across three tiers
- Required YAML frontmatter and legend line
- Verify-after-write checklist

For YouTube-specific content, include:
- **YAML frontmatter**: `tags`, `source` (YouTube URL), `creator` (channel), `date`. Optionally `video_embed: <URL>` for discoverability.
- **Core info**: title, channel link, description key points
- **Video embed**: after the legend line, include an `<iframe>` for a playable preview in Obsidian reading view: `<iframe width="560" height="315" src="https://www.youtube.com/embed/VIDEO_ID" frameborder="0" allowfullscreen></iframe>` — renders inline and is clickable. Also add `video_embed:` in frontmatter.
- **Combined notes + how-to guide**: when the user asks for both "detailed notes" and a "how-to guide" as one note, structure with two clear sections — **Detailed Notes** (what the video covers, key insights, context, claims) followed by **How-To Guide** (step-by-step instructions, terminal commands, config snippets, file paths). Apply tiered highlights across both sections; the guide section should have its own Critical marks for each major step.
- **Structured sections**: one per chapter/topic from the description
- **Transcript integration**: pull direct quotes where they add detail
- **Resource links**: any URLs mentioned in the description

**Destination**: `~/My Vault/Hermes/<Title Case With Spaces>.md` — directly in the `Hermes/` folder, not in a subfolder. Use **Title Case With Spaces** (no dashes, no hyphens) for filenames, e.g. `Shrimp Brainstorming With AI Agent.md` not `shrimp-brainstorming-with-ai-agent.md`. Check case — the vault folder is `Hermes` (capital H).

**Review-first requests and user-supplied prompts:** When the user requires approval before saving—or supplies a Markdown prompt that defines an approval gate—treat that prompt as the governing workflow for the task. Keep the work strictly draft-only until the user approves the exact complete draft and destination. Present the complete note, proposed filename and destination, the complete claim-level fact-checking table, the synchronized unverifiable-claims register, all sources used, and transcript/sourcing limitations; then stop and ask for approval. Do not write to the vault or a workspace fallback, even if the general vault workflow suggests a fallback, unless the governing prompt explicitly permits it.

**Fact-checking quality gate:** When the requested note includes claim-level fact-checking, do not use a generic source label (for example, “DoD materials”) as evidence. Each source used must have a direct URL plus title, author/organization, publication or update date when available, the exact claim ID(s) it supports/qualifies/contradicts, and a relevant limitation or conflict. Claim-table source cells must link directly or use precise numbered cross-references to that complete source entry. A source-family homepage, blocked URL, redirect, or uninspected scan is not evidence of the specific claim: label it `Insufficient` in the source list and preserve or downgrade the claim verdict accordingly rather than implying direct verification. Before presenting a draft, audit every claim-table source reference against its source entry and ensure the verdict is supported by the evidence actually inspected.

### Citation-compliance revision workflow

When revising an existing complete draft for citation compliance, treat the draft as a controlled artifact rather than a fresh summary:

1. Preserve the transcript gate, all claim IDs, timestamps, section order, verdict labels, and user-supplied inline highlight markup unless a source correction genuinely requires a factual change. State any required change explicitly.
2. Build a source ledger before editing claim prose. For every citation, record: exact document title, author/organization, publication or update date when available, stable direct document/page URL, access result, exact claim IDs supported/qualified/contradicted, relevant passage or finding, and limitation.
3. A direct URL is not enough: retrieve and inspect the document. Mark a source **insufficient** when it is a homepage, source-family landing page, search result, blocked/redirected page, unpopulated export, or a document whose relevant passage cannot be inspected. Never describe an insufficient source as verified evidence.
4. Separate evidence status from verdict status. If the requested task requires preserving existing verdict labels, retain the label while narrowing the explanation and explicitly disclosing the evidence gap; do not silently upgrade “plausible” into “Supported.”
5. Replace broad GAO, State Department, DoD, CRS, Space Force, CIA Reading Room, RAND, Congress, or similar family links with stable direct documents where actually accessible. Do not invent predictable URLs or substitute a collection page for the cited record.
6. Keep source references synchronized in both directions: every claim-table source ID must have a complete source entry, and every source entry must list the exact claim IDs it supports, qualifies, or contradicts. The Unverifiable register must contain exactly the claim-table rows labeled `Unverifiable`, with no extras or omissions.
7. Return the complete revised draft, complete claim table, complete Unverifiable register, complete source list, proposed filename/destination, and a concise evidence/validation report. If the workflow is read-only, explicitly report that no file was created, modified, overwritten, or saved.

### Claim-verification report format

For long-form documentary/historical videos (1–4+ hours, high claim density) where the deliverable is a comprehensive fact-checked note with contextual synthesis, use the pattern in `references/claim-verification-report.md`. It documents:

- **Verdict taxonomy** — VERIFIED / PARTIALLY VERIFIED / CONTRADICTED / UNVERIFIABLE / SINGLE-SOURCE DEPENDENT / BASED ON AUTHENTICATED RECORD, with a verdict-summary line
- **Claim table schema** — self-contained claim-wording, verdict, source URLs with access dates, and explanatory notes
- **Beyond the Video section** — legislative, forensic, historical, or scholarly context the video missed, with inline `<mark>` highlights for key findings
- **Corrections & Disputes** — numbered list of places the video was inaccurate or oversimplified, with both sides stated
- **Open Questions** — remaining unresolved scholarly disputes

Complementary to the per-claim evidence record in `references/claim-source-integrity.md`. Use both together when doing claim-level fact-checking for a video note.

### 4a. Long-form video transcript handling

Videos over ~1 hour produce transcripts that exceed ~50K chars and cannot be read linearly in-context. **Which strategy to use depends on video type, not just duration.**

**Full-read pattern (tutorials, guides, step-by-step, technical how-to):**

When the video is a technical walkthrough where the transcript IS the deliverable (commands, configs, numbered steps, detailed workflows, demos with errors shown), read the ENTIRE transcript rather than sampling:

1. **Clean the full transcript** (step 3).
2. **Serialize to a manageable split format** — pickle the `(timestamp, text)` tuples so you can resume cleanly between calls:
   ```python
   import pickle
   with open('/tmp/transcript.pkl','wb') as f:
       pickle.dump(text_lines, f)
   ```
3. **Read in ~500-line chunks** by printing Python ranges from the pickle — one terminal call per chunk, using chapter boundaries as natural break points:
   ```
   for ts,l in t[0:520]: print(ts,l)
   for ts,l in t[520:1050]: print(ts,l)
   ```
4. **Cover every chapter** — technical tutorials often have demo sections where the "gotcha" is as valuable as the main flow. Do not skip mid chapters.
5. **Verify completeness** — the last chunk's final timestamp should cover the video duration (the tail is usually wrap-up/outro, not missed content).

You still need multiple chunk reads but you read ALL of them, not a sample.

**Chapter-sampling pattern (documentaries, biographies, historical overviews):**

When the video is a narrative documentary where the transcript provides framing and context but the factual payload comes from authoritative external sources — use sampling:

1. **Extract chapter timestamps** from the video description (YouTube chapters like `00:00 Intro`, `23:39 Battle of Saipan`)
2. **Clean the full transcript** (step 3) and read it in strategic chunks (~400-500 lines per chunk), jumping by chapter boundaries
3. **Read first and last chapters fully** — they set context and conclusion
4. **Sample mid chapters at ~300-500 line offsets**, adjusting for chapter transition points
5. **Extract for each chapter**: key numbers (casualties, days, ships), tactical innovations, primary-source quotes, turning-point moments
6. **Synthesize across chapters** — look for throughlines (doctrine evolution, technological change, recurring command failures) rather than isolated facts per chapter

See `references/long-video-sampling.md` for a worked example of this pattern.

# Pitfalls

- **VTT deduplication is necessary** — ASR auto-captions produce 2-3 copies of every line. Without dedup the output is unreadable. Use a `seen` set.
- **yt-dlp first, venv fallback** — check `command -v yt-dlp` before creating an install venv. Many systems already have yt-dlp on PATH. The venv route is only for systems where it's missing and `pip3` is unavailable (PEP 668).
- **Long-form content cant be read linearly** — a 3h documentary yields ~200K chars. Reading it in-context from start to finish wastes context budget and loses the forest for the trees. **But sampling is wrong for tutorials** — when the video is a technical walkthrough where the steps/configs/errors ARE the content, read the full transcript in chapter-sized chunks using the pickle-split technique (step 4a). Choose the strategy by video type, not just length.
- **YouTube page format changes** — regex extraction for `shortDescription`, `captionTracks`, etc. depends on YouTube's embedded JSON. If extraction fails, inspect raw HTML for new patterns.
- **Multiple caption tracks and misleading metadata buckets** — `yt-dlp` can return both manual and auto-generated English tracks, and YouTube/yt-dlp may expose an ASR track under a `subtitles` key as well as under `automatic_captions`. Determine the type from the track's actual metadata and URL parameters: `kind=asr`, `caps=asr`, or an `automatic_captions` entry means **Auto-generated**, even if the same track is duplicated under `subtitles`; a genuinely creator-supplied track belongs under `subtitles` without ASR markers. Record the exact selected language, track name, metadata bucket, and classification. Do not infer type solely from the VTT header (`Kind: captions`, `Language: en`), output filename, or use of `--write-auto-subs`.
- **Fact-checking source integrity** — For claim-level analysis, a source-family homepage, search result, or generic organization label is not evidence. Retrieve and inspect a direct document/page that supports the specific claim, record its title, organization/author, date, stable URL, relevant passage or finding, and limitation. If the direct source is inaccessible or the exact claim cannot be checked, mark the claim `Unverifiable` or narrow the claim; never upgrade it to `Supported` from a plausible but uninspected citation, and never invent document-level URLs. See `references/claim-source-integrity.md` for the evidence-record template.
- **Read-only review gate** — When the user requires approval before writing, do not create fallback notes, temporary workspace notes, or vault files. Present the complete draft, claim table, synchronized unverifiable register, supporting sources, proposed Title Case With Spaces filename, and exact destination in the requested response contract, then stop with the user's exact approval question. Only after explicit approval may you check the destination and write the approved content unchanged.
- **Description escaping** — YouTube escapes newlines as `\\n` in embedded JSON. Replace with actual `\n` after extraction.
- **yt-dlp venv is temporary** — when a venv is needed, create in `/tmp/` each time; don't cache across sessions. Prefer system-installed yt-dlp on PATH when available.
- **URL parsing: yt-dlp "This video is unavailable" does not always mean the video is gone** — shared YouTube URLs (`youtu.be/ID?is=...`, `youtube.com/watch?v=ID&si=...`) can have non-standard query parameters appended by the sharing service. Extract the video ID from the path segment between `youtu.be/` and `?` (or `v=` and `&`), strip all other query params, and reconstruct the URL. A misleading "unavailable" error from yt-dlp often means a bad ID, not a missing video.
|- **`--js-runtimes node` warning is non-fatal** — yt-dlp warns "No supported JavaScript runtime" when deno is missing, but `--write-auto-subs` still downloads subtitles without a JS runtime. Don't waste time installing deno; the VTT download works regardless.
|- **Subtitle downloads hit 429 rate limits** — when `--sub-langs 'en.*'` fails with HTTP 429, wait 15-30 seconds and retry with a specific language code from the `automatic_captions` keys in the `--dump-single-json` output (e.g. `en-orig`, `en-US`). The wildcard pattern hits multiple endpoints simultaneously and triggers rate limiting; a specific code is far more likely to succeed.
|- **Don't force transcript extraction for documentary/biographical content** — The ASR transcript of a band/artist documentary contains song lyrics, crowd noise, music-overlap, and narrative filler with very low factual density. The video's metadata (title, channel, date) is the only thing worth extracting directly; the real research belongs to delegated cross-verification against authoritative sources. Use the Delegation path (step 1a) instead.

## Related Skills

- **`vault-note-capture`** — class-level skill for writing tiered-highlighted notes to the Obsidian vault. Load this for the inline `<mark>` format specification. YouTube note-taking uses this skill for step 4.
- **`defuddle-web-extract`** — for extracting clean Markdown from general web pages (articles, docs, blog posts). Use when the source is a text-based page, not a video.
- **`web-research`** — for general web searching. YouTube note-taking is a specialized case of web content extraction.