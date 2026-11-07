---
name: vault-note-capture
description: Write tiered-highlighted vault notes (except how-to guides — plain markdown only).
---

# Vault Note Capture

Write structured, tiered-highlighted notes to the user's Obsidian vault at `~/My Vault/Hermes/`. This is the canonical format for most permanent vault notes, regardless of source. **Exception: how-to guides and instructional documents get plain Markdown** — see §3 Exception below.

## When to Use

- The user provides a YouTube URL and asks for notes saved to their vault
- The user asks you to research a topic and save findings
- The user provides content (transcript, article, comparison) to capture
- The user hands you a rough, unformatted, or meeting-notes-scratch and says "make this better / format this / clean this up"
- Any scenario where you're writing or editing a vault note
- User provides large structured content (web page with repeated sections, prompt packs, API docs, comparison tables) for vault capture

### Distinguish: "save this to vault" vs "improve this note"

Two different user intents, two different workflows:

**"Save this to vault" (chat-first → confirm → write):** The user saw new
content in chat (research results, rule sets, reports), approved it, and now
wants it preserved as a vault note. This is a correct sequence — the content
was shown, confirmed, and only then committed.

**"Improve this note" (existing file → edit directly):** When the user says
"make this note better", "format this note about an existing file", or provides
raw text that belongs in a vault note — **write directly to the vault file**.
Do NOT print the formatted result in chat first. Chat display makes the user
think the work is done, but it isn't — the file hasn't changed. If they have to
say "I don't see it on the note" you've lost trust.

Same rule for adding sections: if they say "add X to the note under Y heading",
edit the file directly under that heading. Do not display the addition in chat.

If the user asks two separate things — (1) format the note, and (2) give
separate advice — deliver them in clearly separated blocks. Format and write
the note first, then give the advice. Do not mix them into one message.

## Workflow

### 1. Research & Extract

Gather the source material using the source-appropriate skill first:
- **YouTube videos** → load `youtube-note-taking` skill for metadata/transcript extraction
- **Web research** → load `web-research` skill for multi-source searching
- **Research via delegation** → dispatch `delegate_task` contracts for deep-dive topics; see `hermes-orchestrator-dispatch` for fan-out and supplement patterns.
- **User-provided content** → use as-is

### 1a. Large Structured Captures Via Extraction Script

When the source is a large structured document (30+ KB, with consistent repeating sections like N prompts, N records, N entries), do NOT hand-transcribe. Writing 40+ entries by hand is error-prone and wastes context. Instead:

1. Read the file from its attachment path or have the raw text in context.
2. Probe the structure: grep for the section markers (e.g., `grep -n "^PROMPT" $file` to find every prompt boundary, `grep -c "^Copy$"` to confirm block count).
3. Write a short Python extraction script that:
   - Walks lines with a state machine (entry header → metadata → body delimiter → body text)
   - Collects each entry: title, explanation (from "What to expect" lines), body (between Copy and Check it lines)
   - Handles part/section headers that organize the content
   - Generates the full markdown file with fenced code blocks
4. Write the output directly to the vault file path.
5. Verify: fence count, entry count, no leaked terminator lines, file byte size.

- The extraction approach is more accurate than manual transcription — the script cannot skip a prompt or lose a paragraph.
- Keep the script in scratch; only the outcome note goes to the vault.
- For sources under ~10 KB with no repeating structure, hand-crafting is still fine.

### 1b. Multi-Source Verification (for single-source content)

When the source is a **single video, article, or user-provided document** — especially biographical or historical content — **do not take its claims at face value.** Even authoritative-looking sources (YouTube narratives, single-author articles, podcasts, forum posts) can contain embellishments, errors, or omissions.

Run a verification pass before writing:

- **Cross-reference key claims** against authoritative sources. For history: Britannica, Wikipedia (with cited sources), National Park Service, academic encyclopedias, government archives. For technical: official docs, vendor knowledge bases, GitHub issue threads.
- **Flag disputed facts explicitly** in the note if sources disagree. Use labels like `[disputed]`, `[sources conflict]`, or phrase as "some historians argue... while others contend..." rather than silently picking a side.
- **Preserve the narrative** — the source material is the main story you're capturing. Verification adds accuracy, not replacement. Note disagreements rather than silently correcting.
- **Budget for this** — a 10-minute video can take 3-5 search calls to verify its 4-6 key claims. That's time well spent; an unchecked error lives in the vault forever.

#### Per-Entity Verification for Biographical/Historical Content

When the source covers multiple people, bands, events, or entities — especially biographical material — **verify each subject against its own authoritative article**, not just the parent topic.

**Use-case example:** A YouTube documentary about a band with four members. The band's Wikipedia article does not contain all four members' biography details. Each member's individual Wikipedia article is needed for birth/death dates, career timelines, and post-band life.

**Workflow before writing:**

1. List every named entity (people, bands, organizations, significant events) that is a major subject of the note.
2. For each, identify one or two authoritative sources (individual Wikipedia articles, official biographies, NPS/Britannica pages for historical figures).
3. Fetch each separately using `web_extract` or the Wikipedia API. Do not assume a single "band" article covers individual member biographies.
4. Compare the source material's claims per-entity against each entity's authoritative source. Claims about Member A are checked against Member A's article, not the band's article.

#### Inline Verification Labeling

For mixed-source notes where one source (e.g. a video) provides the main narrative and authoritative sources provide correction or confirmation, label each claim's trust level inline so the reader — and future agents — knows what was checked:

| Label | When to use |
|---|---|
| `[verified: SourceName]` | Claim confirmed by an authoritative, independent source |
| `[single-source from the primary source, flagged]` or `⚠ single-source: <reason>` | Claim from the primary source that could not be independently confirmed — do not state as established fact. The `⚠` emoji shorthand is more compact and is the form used in Retrofit and Biographical note preservation rules. |
| `[sources conflict: X says A, but Y says B]` | Irreconcilable factual disagreement between sources — state both, never silently choose one |

**Placement:** inline after the claim or at the end of the paragraph containing it. Use brief labels; the prose should still read naturally.

**Dispute-preservation rule:** When the primary source makes a claim that an authoritative source contradicts, **do not silently correct it.** State both versions and label which source says what. Silently correcting loses the original research record and misleads the reader into thinking there was never a dispute.

### 2. Distill to Core Content

Identify the key talking points, highlights, and core ideas. Organize them into sections.

### 3. Apply Three-Tier Highlighting

Every note uses inline `<mark>` tags (NOT Obsidian callouts) with these tier colors:

| Tier | Color | Hex | Coverage |
|---|---|---|---|
| **Critical** | 🟥 Red | `#ff6b6b` | Core thesis, key decisions, pricing, must-remember frameworks, actionable takeaways. What you'd want at a glance. |
| **Important** | 🟨 Yellow | `#ffd43b` | Supporting depth, architecture, caveats, quality concerns, how-to context. Read when critical items need backing. |
| **Notable** | 🟦 Blue | `#a5d8ff` | Colorful quotes, backstory, tool trivia, optional extras. Skimmable. |

**Format rules (strict):**
- Highlight **words and phrases**, NOT entire sections or paragraphs
- Be selective — a dense note might have 2-5 Critical highlights, 3-6 Important, 2-5 Notable. This budget is for notes you are WRITING. When retrofitting marks onto a long existing note, the budget is content-driven, not count-driven — see "Retrofit Workflow: Highlighting an Existing Note" below.
- If you're highlighting everything, you're listing, not tiering
- Place the `<mark>` inline around the exact word or phrase that matters most
- A single paragraph can contain multiple inline highlights of different tiers

**Example:**

```markdown
AI can function as a <mark style="background:#ff6b6b;color:#000">free, 24/7 external executive function support system</mark>
for ADHD brains — <mark style="background:#ffd43b;color:#000">not a replacement for therapy, coaching, or critical thinking</mark>,
but a tool to <mark style="background:#ff6b6b;color:#000">reduce cognitive load and bridge the gap between intention and action</mark>.
```

### Exception: How-to Guides and Instructional Documents

How-to guides, setup guides, and instructional step-by-step documents do NOT receive tiered highlighting. The `<mark>` tags interfere with copying commands, config blocks, and code snippets — the core deliverable of these documents.

- Omit `highlight_tiers` and `creator` from YAML frontmatter
- Omit the legend line below the title
- Use standard Markdown formatting only (headings, lists, code blocks, bold/italic for emphasis)
- Do include standard frontmatter tags (e.g. `how-to`, the topic tags), `source`, and `date`

### Hybrid Notes: Research With Embedded How-To Sections

Some notes are primarily research, overview, or analysis but **contain usage sections** (command references, config examples, keybinding tables). The user's standard expectation: highlight the research/analysis parts normally, but **leave how-to sections plain** — no `<mark>` tags on command blocks, config paths, install steps, or keybinding tables, so those stay copy-paste clean.

- Keep `highlight_tiers` in frontmatter and the legend line — the note is still tiered overall
- Only the how-to sections themselves omit `<mark>` tags
- In the note body, embed a brief note explaining the hybrid layout so the reader (and future agents) understand the split: e.g. *"How-to sections intentionally left unhighlighted so commands stay copy-paste clean."*
- Do NOT skip highlights entirely. Research and descriptive content in a hybrid note gets the full three-tier treatment
- Do NOT omit `highlight_tiers` from frontmatter — the note is not a pure how-to guide

### Exception: Input Notes (Quick Capture)

Input notes are quick intake captures — lesson notes, scratch content, raw notes from a video or course. They live in the `Input/` folder of the vault and follow a different pattern from permanent Hermes notes:

- **Location:** `~/My Vault/Input/<Title Case>.md`
- **No tiered highlighting** — plain Markdown only. No legend line, no `<mark>` tags.
- **Frontmatter:** `tags: [input]`, `status: closed`, include `source:` and `related:` wiki-links to other notes.
- **Content additions via `patch`** — sections are inserted under existing headings. Read the file fresh before each sequential edit (the note may grow from a concurrent user edit, shifting line positions — see Pitfalls: stale file reads).
- **Destination folder is `Input/`, not `Hermes/`** — the skill's default destination rule does not apply.

If the user asks to promote an Input note to a permanent Hermes note, follow the full vault-note-capture workflow (tiered highlights, legend, `Hermes/` destination).

### Exception: Feature Backlogs, Planning Documents, and Checklists

Feature backlogs, planning documents, and task-checklist notes do NOT receive tiered highlighting. The `<mark>` tags interfere with the actionable purpose — these documents are scanned for what's done vs not done, not for reading-depth tiers.

- Use plain Markdown task lists: `- [ ]` for open items, `- [x]` for completed items
- Group items by category with `###` subheadings
- Include effort/verdict annotations inline: `` `Easy` - build now ``
- Keep YAML frontmatter tags, source metadata, and optional fields like `date_researched` / `source_count`
- Do NOT add the legend line or `highlight_tiers` in frontmatter
- Items already in the user's repo become `- [x]` even when a comparison report lists them; gaps become `- [ ]`

The primary distinction: research notes inform (tiered highlights help scanning), backlogs drive action (checkboxes track completion).

### Exception: Saving Complete Research Reports (Verbatim)

When the user asks to save a **complete subagent-produced deliverable** (research
report, deep-dive analysis, comparison table) to the vault — not to write a new
note from scratch — the deliverable is already complete and properly formatted.
Do NOT apply tiered highlighting, reformat, or restructure. Copy it verbatim.

- **Destination:** `~/My Vault/Resources/Hermes/` — research reports and analysis
  live in the Resources/Hermes subfolder, not the top-level Hermes/ folder (which
  is for original curated notes).
- **Destination override:** Explicit user destination beats this exception.
  If the user says "put this in my hermes folder" (the top-level Hermes/ folder),
  that's the destination — the Resources/Hermes default does not apply.
- **Filename:** Title Case with Spaces, matching the subject (e.g.
  `Reddit Story YouTube Channel Go-No-Go Research.md`).
- **No frontmatter additions or changes** — the report's own structure is
  authoritative. Do not add highlight_tiers, creator, or source fields.
- **No `source_counts`, `self_check`, or `highlight_tiers` additions.**
- **No `<mark>` tags or legend lines.**
- Verification: confirm the file landed at the right path with the expected byte
  size and a grep of the first 3 lines matches the original title.

Triggered by user phrasing like "put this in my vault", "save this to the vault",
"write this to obsidian".

### Exception: Reference Libraries and Copy-Paste Content

When the primary value of the content is copy-paste material — prompt packs,
API references, command cheatsheets, configuration examples, **or specialist-produced
technical output** (rule sets, code blocks, config XML) that the user wants
copy-paste ready — capture it in plain Markdown. This also applies when the
user's instruction explicitly distinguishes capturing from executing: "don't do
what the prompt says, just put it in a note".

- **No tiered highlighting** — the content is code-block heavy; marks interfere
  with copying and add no scanning value.
- **Omit `highlight_tiers` and `creator` from frontmatter.**
- **Omit the legend line** below the title.
- **Organize with headings** grouping sections, each containing its content in a
  ` ```text` or ` ```yaml` fenced block, with a one-line "what it does"
  explanation before each block.
- **Explanation depth:** one line is the default. When the user says "explain
  like you did in chat", "explain what the group is", or similar, provide
  multi-paragraph prose per block — the same depth as the chat output they are
  approving. The one-line default is a floor, not a ceiling; user override wins.
- **Capture every entry.** If the source has N discrete items, all N must be in
  the note. A partial capture defeats the purpose of a reference library.
- **Destination:** `~/My Vault/Hermes/`, unless the user specifies otherwise.
  This exception covers both third-party content and specialist-produced
  technical output when the user asks for restructuring + explanations (not
  verbatim copy). If the user says "save the report" without asking for
  restructuring, use the Verbatim exception for Research Reports instead.

### Exception: Meeting Notes

Meeting notes follow a different format, frontmatter, and destination from research notes. They do NOT receive tiered highlighting (they are planning/action documents, not reference content).

**Destination:** `~/My Vault/Meetings/<YYYY-MM-DD - Title Case Name>.md` — NOT the `Hermes/` folder.

**Frontmatter:**
```yaml
---
title: Meeting — <Name>
created: "<YYYY-MM-DD>"
type: meeting
status: open
date: "<YYYY-MM-DD>"
attendees: []
tags:
  - meeting
---
```
Omit `highlight_tiers`, `creator`, `source`, and the legend line entirely.

**Structure:**
- **Discussion** — raw notes reorganized into clear groupings by topic, speaker, or organization (e.g. "NOMMA End:" / "ICT End:" boundaries from the raw notes). Normalize tab-indented or `|-` style shorthand bullets into readable Markdown bullets.
- **Decisions** — what was explicitly decided. Leave empty (or omit the section) if none are recorded. Do NOT infer decisions from discussion items.
- **Action Items** — a Markdown table with columns Task | Owner | Due | Done. Only items that were explicit action assignments in the raw notes become rows. Use `[ ]` for open, `[x]` for done. Do NOT invent owners or due dates.

**Reorganization workflow (raw messy notes → clean meeting notes):**
1. Read the raw file entirely. Identify org/speaker/section boundaries from the original (lines like "NOMMA END:", "ICT End:", or speaker names).
2. Normalize formatting: strip tab-prefixed or `|\t-` style bullet syntax, flatten excessive indentation, unwrap malformed YAML frontmatter blocks.
3. Group discussion content under the original section headers — clean up line breaks and whitespace only. Never rephrase, reorder claims, or add analysis not present in the source.
4. Extract explicit action items into the table. "Email Aaron about X" is an action. "We talked about doing Y" without an owner is discussion content — it stays in Discussion, not Action Items.
5. Preserve `attendees: []` as-is if empty. Do not invent attendee names.
6. Write the file directly (do not display formatted result in chat first — see §Pitfall: displayed-in-chat-not-written-to-file).

### Exception: Person/Contact Notes

Quick contact-card notes for people in the vault (like a Rolodex entry). These go in a different location and have their own format — no tiered highlighting, no research workflow.

- **Destination:** `~/My Vault/Resources/People/<Person Name>/<Person Name>.md` — a folder per person with the note file inside.
- **Frontmatter fields — populate only what's given:**

  ```yaml
  ---
  Company:
  Location:
  Title:
  Email:
  Website:
  aliases:
  Phone Number:
  ---
  ```

  Use the fields exactly as shown (Company, Location, Title, etc.), not other YAML conventions. Leave a field blank (value absent) if the user didn't provide it.

- **Body sections (always present even if blank):**
  - `## Notes` — free-form bullet notes about the person/contact
  - `#### Last met` — date or note of last interaction

- **No tiered highlighting** — plain Markdown only. No `<mark>` tags, no legend line, no `highlight_tiers` in frontmatter.
- **No `source` or `creator` in frontmatter** — these are vault-internal reference notes, not research captures.

### 4. Note Structure

Every vault note must include:

**YAML frontmatter:**
```yaml
---
tags:
  - source-type (youtube, research, comparison)
  - topic-tags
author: Hermes
source: <URL or origin>
creator: <channel/author if applicable>
date: <YYYY-MM-DD>
highlight_tiers:
  - Tier 1 — Critical
  - Tier 2 — Important
  - Tier 3 — Notable
---
```

**Author field (standing rule, Liam 2026-10-28):** every note Hermes creates sets `author: Hermes` in frontmatter.

**Legend line** just below the title:
```markdown
> **Legend:** <mark style="background:#ff6b6b;color:#000">Critical</mark> · <mark style="background:#ffd43b;color:#000">Important</mark> · <mark style="background:#a5d8ff;color:#000">Notable</mark>
```

**Destination:** `~/My Vault/Hermes/<Title Case With Spaces>.md` — directly in the `Hermes/` folder. Use **Title Case With Spaces** (no dashes, no hyphens) for filenames, e.g. `My Note Name.md` not `my-note-name.md`. **Exception: meeting notes** go to `~/My Vault/Meetings/` with the date prefix format (see §3 Meeting Notes).

### Biographical / Historical Notes

For biographical, historical figure, or event-based notes, the standard structure expands naturally. These optional sections complement the core (frontmatter, legend, tiered highlights), with one exception: **notes sourced from deep research** that carry inline evidence grading (plain = 2+ authoritative sources, single-source labels, disputed labels) **skip the tiered `<mark>` highlighting and the legend line** — the evidence labels serve the same scanning purpose. The frontmatter, sections, and citations are still required.

Biographical notes that are NOT deep-research-sourced (e.g. written from a single article or user-provided content) still get the standard tiered highlighting.

- **Background** — early life, family, formative experiences
- **Historical Context** — what was happening in the world at the time (for persons unfamiliar to the reader)
- **Major Life Events** — chronological key events, each briefly described
- **Significance** — why the person or event matters at scale
- **Controversies or Criticism** — unresolved debates, moral complexity, conflicting sources, darker elements of the record. **Do not sanitize.** A note that omits controversy is a hagiography, not a reference.
- **Legacy** — how they are remembered, pop culture depictions, historical treatment over time
- **Relevant People** — `[[Obsidian wiki links]]` to related figures, with brief role notes
- **Related Topics** — `[[Obsidian wiki links]]` to related events, concepts, or periods
- **External Links** — separate subsections for artworks/portraits, primary sources, books (with URL + one-line annotation), and reliable websites

**User preference: no video-claims comparison table, no Self-Check section.** When the source is a video (YouTube, documentary), the final vault note should NOT include a side-by-side comparison table of "video claim vs verified fact" — the research integrates verification inline via evidence labels and the Disputed/Unverified section. The note should also NOT include a Self-Check section at the bottom; the research process includes its own verification and that artifact is for the researcher, not the reader. Prefer `related_notes` in frontmatter (wiki-links to 2-3 related vault notes) over `source_counts` — source counts are implicit in the citations and source appendix.

These are additive — the core structure (frontmatter, legend, mark highlights) is always present, and biographical notes should not have fewer than the core.

**Band/artist research notes** (music documentaries, band histories) follow a specific variant of this structure: see `references/band-research-note.md` for the canonical sections (Overview → Formation → Members → Discography → Downfall → Sources → Related), per-member subsection patterns, cross-note consistency rules, and the verification-tagging conventions used across the vault's existing band notes.

**Family-history / military-record research notes** (genealogy, a veteran's service, a family lead) follow the same evidence discipline plus genealogy-specific rules — name-suffix variant searching (Jr/Sr/II/none), user-supplied relationships as labeled leads, absence-of-record logic, unit-vs-individual separation — see `references/family-history-research.md`.

### 5. Verify

After writing, re-read the file with `read_file` to confirm:
- No broken `<mark>` tags (missing closing tags)
- All hex colors are correct
- Tiers are used sparingly (not everything highlighted)
- Legend is present at the top
- **No stray session-commentary artifacts in source citations or narrative text** — grep for phrases like "see note structure", "not required here", "Self-Check removed", session-metadata markers, or other text that clearly belongs to a subagent's internal output wrapper rather than the note. These leak into the final note when content is extracted from a subagent's return without cleaning.
- **All URLs are clean** — no garbled domains (e.g. `venerable$breakfastclub` instead of `veteransbreakfastclub`), no extra spaces or stray parentheses inside URL citation blocks.
- **Narrative paragraphs are intact** — the first sentence of each section reads naturally and doesn't start mid-phrase.

For an approved draft, also perform an exact-content comparison against the extracted Markdown before reporting success. Confirm the absolute destination path, byte size, line count, and every requested structural invariant from the user's checklist. Keep verification output separate from the note; never append a validation report to the Markdown artifact.

### 6. Extracting an Approved Draft from a Delegation Wrapper

When approved content is embedded in a YAML-like delegation summary under `deliverables.draft: |`:

1. Locate the `draft: |` marker.
2. Start at the first subsequent indented Markdown frontmatter delimiter (`    ---`), not at the wrapper's blank line.
3. Stop immediately before the next top-level wrapper key, typically `claim_table: |`, so `supporting_lists`, `evidence`, `validation`, `risks`, and `unresolved_items` cannot leak into the note.
4. Remove exactly the wrapper's four-space block-scalar indentation from each draft line. Preserve Markdown text, blank lines, punctuation, verdicts, citations, links, and trailing newlines.
5. Require the extracted content to begin with `---` and contain a closing frontmatter delimiter before writing.
6. Write only to the explicitly approved destination. If the user supplied explicit authorization and a destination, an inaccessible destination is a blocker—not permission to use the normal workspace fallback.

Do not copy the entire delegation artifact or use a broad regex. After writing, compare destination bytes with extracted bytes, then re-read the destination. See `references/approved-draft-wrapper-extraction.md` for the deterministic boundary and validation recipe.

**Tag-balance check (recommended after any vault write):**
```bash
# Count open vs close tags — should match
open=$(grep -oc '<mark[^>]*>' "/path/to/file.md")
close=$(grep -oc '</mark>' "/path/to/file.md")
echo "Open: $open | Close: $close"
[ "$open" -eq "$close" ] && echo "OK" || echo "MISMATCH"
```

If the count shows a mismatch, run a line-by-line scan to find the culprit:
```bash
python3 -c "
import re, sys
with open(sys.argv[1]) as f:
    lines = f.readlines()
for i, line in enumerate(lines, 1):
    o = len(re.findall(r'<mark[^>]*>', line))
    c = len(re.findall(r'</mark>', line))
    if o != c:
        print(f'Line {i}: opens={o}, closes={c}')
        print(f'  {line.rstrip()[:200]}')
" "/path/to/file.md"
```

**Known false positive:** Literal `<mark>` inside backtick-wrapped inline code (e.g. `` `<mark>` ``) is counted as an open tag by grep/Python regex but is not actually an HTML tag. Inspect the flagged line manually — if the extra `<mark>` is inside backticks, the HTML is valid and no fix is needed.

## Retrofit Workflow: Highlighting an Existing Note

When the user asks to "highlight X note" on a note that already exists in the vault (e.g. a long research note), the job is to apply tier marks to existing prose — not to rewrite it. The retrofit is content-driven, not count-driven: a 200-line research note legitimately carries 10+ Critical marks because each section has its own payload. Do NOT trim highlights to fit the writing-mode budget, and do NOT invent a per-note cap.

Two things are ALWAYS preserved exactly: frontmatter (all fields) and the user's evidence-grading tags (`⚠ single-source`, `⚠ pop-source`). Evidence tags sit OUTSIDE the `<mark>` spans — highlight the claim, not the tag. The existing legend line stays as-is (its 3 marks do not count toward content tiers). If no legend exists, add it below the title.

Selecting what to highlight (scan each section for):
- **Critical (red):** headline numbers a reader must catch (test counts, release totals, death/cancer estimates), verdicts on contested claims (named an urban legend), record-setting or first-ever facts, named incidents with human stakes.
- **Important (yellow):** supporting stats that back a Critical claim, caveats, method/context ("organized as a PR demonstration"), disputed-but-unconfirmed figures, notable discrepancies.
- **Notable (blue):** trivia, naming conventions, anecdotes (pigs in uniform, one-frame camera capture), colorful quotes, minor firsts.

Mechanics (verified working, 2026-08-30, 205-line note):
1. Read the whole file first; map mark candidates before editing.
2. Apply in 2-4 section-grouped batches using `patch` mode=patch (multi-hunk) — one batch per major section cluster. Never `write_file` (full overwrite risks frontmatter/evidence tags and loses the diff view).
3. Each hunk must include enough context to be unique; include the section header in the hunk context so patch can't bind to the wrong instance.
4. Verify with the tag-balance check below. Report tier counts, tag-balance result, and byte-size delta; keep that report out of the note.

## Vault Accessibility

The vault path `~/My Vault/` may not exist on the current machine (Docker containers, remote shells, CI runners). **Always check if the vault path is accessible before writing.**

**If the vault is inaccessible:**

Before using a fallback, check whether the user supplied a stricter prompt or explicitly required approval before any file operation. A governing prompt or explicit no-write gate overrides the normal workspace fallback: report the inaccessible destination and stop without writing anywhere until approval and a destination are authorized.

If no stricter no-write gate applies:
1. Write the note to the active workspace (default: `/workspace/`) with the same filename, formatting, and tiered highlights
2. Inform the user: "Vault not accessible from this environment. Saved to `<workspace-path>` — copy to your vault."
3. Do NOT skip the note — write it to the workspace as a fallback

**Permanent Fix: Container Volume Mount**

If the vault is inaccessible because you're running in a Docker container (common with Hermes WebUI), the root cause is almost always that the host home directory isn't mounted into the container.

**How to diagnose:**
- Check what's in `/home/` — if you only see `hermeswebui` (or another container user) and NOT `liam` (or the user's actual username), the host home directory isn't mounted.
- Check `/proc/mounts` or inspect the Docker container: run `docker inspect <container-name>` for the `Mounts` section on the host.

**The fix — one-line addition to docker-compose.yml:**

Find the compose file (commonly `/app/docker-compose.yml` on the Proxmox host or wherever the container was launched from). Add one volume mount:

```yaml
    volumes:
      # ... existing mounts (usually .hermes and /workspace) ...
      - /home/liam:/home/liam   # ADD THIS — gives the container full host home access
```

Then recreate the container:

```bash
cd /app && docker compose up -d
```

**What this unlocks:** After the volume mount, the container can read/write the user's entire home directory — vault at `/home/liam/My Vault/`, wiki at `/home/liam/Resource/AI-Wiki/`, dotfiles, scripts, everything.

**When you can't add a mount (SSH alternative):**
If mounting isn't possible (different machine, no Docker access), generate an SSH key in the container (`ssh-keygen -t ed25519`), have the user authorize it in their `~/.ssh/authorized_keys`, and SCP/rsync files as needed. The volume mount is much simpler and should be preferred.

**If the vault is accessible:** proceed with the standard workflow below.

## Reviewing Existing Vault Notes

When asked to analyze the user's vault conventions, note-taking patterns, or template preferences:

### Corpus-First Methodology

1. **Survey the full vault before drawing conclusions** — one note does not define a pattern. Run terminal stats: frontmatter key frequency, status values, tag counts, folder/file counts, existing templates.
2. **Check for pre-existing templates** — `~/My Vault/Templates/` may already contain templates (Default Input Note, Daily Note, Meeting Template, Project/Area/Resource/Archive Hubs). Don't reinvent what's already there.
3. **Status values are the dominant workflow signal** — the vault uses `open` (entry), `active` (in-progress), `closed`/`complete` (done), `draft` (unfinished). Recommend these existing values rather than introducing novel ones.
4. **Leaning on the `input` tag** — `input` is the single most-used tag across the vault (83 instances, vs next at 61). When designing intake/input note templates, this is the established convention.

See `references/vault-pattern-survey.md` for the concrete commands.

### Pitfall: single-example generalization

When the user asks about their note-taking style or template preferences, they mean the corpus. A template recommendation based on one CCNA note misses all the other note types (meetings, daily notes, research, projects, hubs) and the user will correct you. Base vault-pattern advice on corpus-wide stats: check status distribution, tag frequency, template files, folder structure. If asked for more evidence after giving an answer, the first step is always "widen the sample from 1 to N."

## Pitfalls

- **Do NOT use Obsidian callout syntax** (`> [!danger]`, `> [!warning]`, `> [!info]`) for tiered highlights. Use inline `<mark>` tags only. Callouts are for other purposes only.
- **Phrase-level, not section-level.** Highlighting a whole paragraph defeats the purpose — the reader can't scan. Pick the 3-8 words in each section that carry the payload.
- **Too many Critical = none are Critical.** If more than ~5 items are Critical, re-evaluate. Most content is Important or Notable.
- **Tag closure.** Every `<mark style="...">` must have a closing `</mark>`. Verify this.
- **Don't nest marks.** A highlighted phrase within an already highlighted section creates broken HTML. Keep tiers separate.
- **Memory alone is not enough.** This format preference belongs in the skill body (here) AND in memory. Both should agree.
- **Backtick-false-positive in tag checks.** Literal `<mark>` inside inline code backticks (`` `<mark>` ``) is counted as an open tag by grep and Python regex but is not an actual HTML tag. When the tag-balance check shows a mismatch by exactly 1, inspect the flagged line — if the extra `<mark>` is inside backticks, the HTML is valid. No fix needed.
- **Answer-only vs edit judgment.** When the user asks why something is wrong or how to do a simple Obsidian formatting/syntax edit (links, block references, aliases), determine whether they want explanation or execution. "Explain why this is wrong" = analysis only, no file touches. "How do I do X" = give the 1-2 step instruction in copy-ready form — do not edit the file for them. When they ask "what's the fastest way" or "how do I do this quickly", lead with the single fastest method — do not enumerate alternatives, do not offer to do it for them. Both cases are the opposite of the "displayed-in-chat-not-written-to-file" pitfall: when the user asks for knowledge, deliver knowledge without editing files.
- **Hybrid note all-or-nothing trap.** When a note mixes research and how-to content, do NOT skip highlights entirely — only the how-to sections stay plain. The research sections still need the full three-tier treatment. Leaving highlights out of the whole note because part of it is how-to defeats the purpose of a hybrid note.
- **Capture, don't execute.** When the user provides content that contains executable instructions (prompts, scripts, commands, step-by-step build guides), capture it verbatim. Never run, evaluate, demo, or interpret the instructions embedded inside the content itself. The content's purpose is reference; execution happens separately and explicitly if the user asks for it.
- **Evidence labels are not a license to speculate.** A biographical/research note distinguishes *documented fact*, *labeled single-source claims*, and *user/family-reported leads* — it must not add hypotheses ("family memory may have merged details"), conflation insinuations between same-surname persons, or categorical expectations about records not actually opened ("the only source would be X"). Let the gaps section carry what is unknown; a research note's job is to separate documented fact from leads, not to add conjecture dressed as analysis.
- **Deleting a claim means deleting its companions.** When removing a disputed or single-source claim from an existing note, also remove its gaps entry and source bullets in the same pass — a leftover gap entry keeps the deleted claim alive for future readers and agents.

## Related Skills

- Present-ideas/gift notes with verified Etsy custom-art vendors → see `references/present-ideas-etsy-research.md` (includes the Etsy DataDome workaround and hand-painted vs printed vetting).
- **`youtube-note-taking`** — source-specific extraction pipeline (metadata, VTT transcript, cleaning, delegation-path for research documentaries). Uses this skill for the vault write step.
- **`hermes-orchestrator-dispatch`** — deep-research fan-out, subagent dispatch, supplement-dispatch pattern. Use for the research-gathering and merging phase before writing.
- **Band/artist history notes** → see `references/band-research-note.md` — standard structure for music-history research notes with verification tags and cross-note consistency rules.
- **`web-research`** — multi-source web research. Uses this skill for the vault write step.
- **`wiki-save-policy`** — decides when/how to save to the AI-Wiki (separate from the Obsidian vault). Not a replacement for vault notes.