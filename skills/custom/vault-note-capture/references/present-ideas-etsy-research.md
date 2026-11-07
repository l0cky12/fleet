# Present-Ideas Notes with Etsy Commission Research

Reusable recipe for "make me a [Recipient] present ideas note" + `find me an Etsy vendor
who will custom-paint X` requests. Combines vault note creation with verified Etsy research.

## When to use
- User asks for a gift/present-ideas Obsidian note, often with a custom-art lead idea
  (e.g. "painting of Lenore for Mom's birthday", "painting of Leroy for Brooke").
- User asks to find an Etsy seller who does custom paintings/portraits at a budget price.

## Workflow

### 1. Create the note skeleton first (parallel with research)
Path: `~/My Vault/Hermes/<Recipient> Present Ideas.md` (Title Case With Spaces).
Structure per `vault-note-capture` SKILL.md:
- YAML frontmatter (tags: personal/ideas/gift; date; source: personal-brainstorm)
- Legend line at top
- **Lead idea** section — the custom-art concept as Critical, with a `### Where to
  commission it` subsection holding a placeholder note ("research in progress").
- `## Other Ideas (backlog)` section for future additions.

Clarify the subject type (is Lenore a cat? a pet?) before finalizing wording — ask once.

### 2. Vet Etsy sellers — DataDome workaround
Etsy blocks live scraping (DataDome) for both browser and curl. **Do not fabricate shops,
reviews, or ratings.** Verified method:
- Discover candidate shops via press roundups (e.g. PureWow, Cuteness) and Reddit
  artist threads, NOT trust front-page results.
- Verify each `etsy.com/shop/<name>` URL **exists** and pull review score/count/pricing
  from **Internet Archive (Wayback Machine) captures** of that exact URL.
- Report counts as "as of <capture date> — likely higher now." Flag any rating/field that
  could not be extracted rather than inventing it.

### 3. Distinguish hand-painted vs printed/digital (key buyer fact)
Real hand-painted custom pet portraits rarely start under ~$75–85. Below that, listings
are usually **digital downloads or printed-to-canvas**, not actual paintings. When the
user asks for "a painting", prefer genuine painted picks and explicitly flag printed/
digital options (or caricature shops like DUglyArt as a budget/fun tier).

### 4. What the buyer supplies the artist
Clear, well-lit, high-res photo (face-on ideal; 2–3 angles to capture markings);
distinctive coloring/patterns; message seller first to confirm quality and pose.
Turnaround for hand-painted originals ~5–14 days, usually with digital preview/approval.

### 5. Fill both notes, then verify
Reuse the SAME verified vendor list for every present-ideas note in the batch.
After writing: run the vault-note-capture tag-balance check (`open` == `close` for
`<mark[^>]*>` and `</mark>`).

## Pitfalls
- Never state a shop/review/price that wasn't verified (Etsy is bot-walled).
- Don't relabel printed canvas or digital downloads as "paintings" without flagging.
- Ask about each subject's type once rather than guessing pet vs person.