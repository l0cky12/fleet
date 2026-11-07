---
name: document-production
description: "Document production from user interviews via clarify."
---

# Document Production from User Interviews

For documents that need personal/user-supplied factual content: resumes, cover letters, recommendation letters, reports, proposals. Does NOT cover vault notes or infrastructure guides (use vault-note-capture or infrastructure-guide-authoring).

## Procedure

### Phase 1: Gather fact base (interview)

1. **Read-only discovery first**: check for existing files, prior versions, templates on disk. Don't ask the user for what you can find.

2. **Multi-round clarify interview**: each round batches independent questions (use one `clarify` call, NOT several sequential ones).
   - Provide a concrete example + recommended default for each question (user corrects or confirms)
   - Use open-ended questions for numbers/metrics — do NOT use "Other" free-text as a choice option (user selects Other without typing, requiring a follow-up round)
   - Ask for format/layout preferences. If user references an external layout (e.g. Reddit post), ask for a screenshot — login walls block direct scraping

3. **Content-specific rules for work-history documents (resumes):**
   - Bullets MUST be impact-first: "how did you help the organization?" not just duty descriptions
   - Use metrics when available: downtime reduced %, time saved, dollars saved, incidents caught, devices managed
   - When no exact number: ask for a rough range or use the placeholder `[X]` for user to fill later — do NOT stall on missing metrics
   - Do NOT invent metrics (fabricated numbers are disqualifying on a resume)

4. **Wait for explicit go-ahead** before building. Answered questions are not confirmation.

### Phase 2: Build the document

5. **Render as PDF**:
   - First choice: WeasyPrint (needs pango/cairo system libs — often unavailable without root)
   - Fallback: **fpdf2** (pure Python, no system deps). Use `FPDF(core_fonts_encoding='windows-1252')` and manage multi_cell positioning with new_x for inline continuation
   - HTML→image: **xhtml2pdf** → **pypdfium2** — for email screenshots and web mockups where real HTML/CSS layout is needed. Pure Python, no system libs required.
     Install: `pip install xhtml2pdf pypdfium2 Pillow`
     Template: this skill's `templates/html-to-png-render.py`
     Design HTML for xhtml2pdf's limited renderer: use table-based layout (no CSS grid/flex/positioning), replace unicode/emoji glyphs with ASCII-safe text before rendering, and avoid CSS `border-collapse` (silently ignored).
     Set `@page { size: {w}px {h}px; margin: 0; }` in the HTML to fit content on one page. Content taller than the @page height silently overflows to page 2 (only page 1 is rendered into the PNG).
     After rendering: assert `len(doc) == 1` — if overflowed, bump `{h}` and re-render. Scale=2 for retina quality.
     Verify the final render with a vision subagent (delegate_task with images) to catch layout and glyph defects invisible to text/code checks.
   - Body text minimum 10pt. Layout from user's reference screenshot preferred over guessing

6. **Verify the output**:
   - Page count + text extraction via **pypdf**: `PdfReader(path).pages[0].extract_text()` — check all required section labels and contact fields are present
   - One-page documents: assert final page count == 1 via pypdf after generation; tighten spacing before shrinking font below 9.5pt
   - **Embed a required-strings checklist in the generator script** with an `assert` — regeneration self-validates after every edit, catching forgotten placeholders and content drift.
   - Content: re-extract text and check required-strings programmatically after every revision

7. **Render preview image**: use **pymupdf** (fitz): `doc = fitz.open(path); doc[0].get_pixmap(dpi=150).save(preview.png)`

### Phase 2.5: Iterative refinement

When the user provides feedback (new metrics, placeholder fills, wording changes):

9. **Edit the generator script in place** — never rewrite from scratch. Use `patch` to replace placeholder strings or bullet text.
10. **Update the in-script verification checklist** to match the new content.
11. **Regenerate and re-verify**: re-run the generator, check page count remains 1, re-extract text and confirm all required content survived the edit.
12. **Re-render the preview PNG** with pymupdf at 150 DPI and copy the fresh files to the workspace.

### Phase 3: Deliver

13. **Deliver to user**:
   - If this session has a kanban task: attach via kanban_attach or kanban_request_review
   - If no kanban task exists: copy deliverables to `/home/liam/.hermes/profiles/orchestrator/home/workspace/` and report the paths
   - For PNG/screenshot deliverables in WebUI chat: after copying to the active workspace, emit `![alt text](file:///absolute/path/to/file.png)` in markdown — the WebUI renders it as an inline artifact card via the api/media pipeline, no base64 needed. Verify the path is under the active profile workspace or a Hermes home root (these pass the media allowlist; `/workspace/` may not).
   - Keep the master generator script at a durable path (`/home/liam/Projects/<project>/`) so user can rebuild

## Pitfalls

- **Reddit content is login-walled**: web_extract returns empty. Ask user for a screenshot — faster than Wayback or archive.today
- **fpdf2 encoding**: always use `core_fonts_encoding='windows-1252'` — default encoding breaks special characters (em dashes, curly quotes)
- **fpdf2 multi_cell positioning**: set `x` explicitly after each multi_cell, or use `new_x=XPos.RIGHT` for inline continuation
- **Clarify "Other" free-text pitfall**: when the only free-text option is "Other — type in", users select "Other" then type nothing. Use open-ended questions or fixed choices, not "Other" as a workaround for open-ended input
- **Layout from screenshot**: delegate to a vision-capable subagent for full transcription (colors, positions, spacing) — never guess from a vague description
- **One-page overflow**: after regeneration, re-verify page count programmatically. Never assume a layout tweak kept it on one page
- **HTML→image (xhtml2pdf) glyph limitations**: unicode/emoji glyphs (⋮ ▸ 🗑 ☜) render as blank boxes — replace with ASCII-safe text alternatives before rendering. CSS `border-collapse` is silently ignored. Always verify render output with a vision subagent (delegate_task with images) to catch defects invisible to text/code checks.
- **xhtml2pdf page overflow detection**: content exceeding the @page height overflows silently to a second page. The render script takes `page.get_size()` from page 1 only. Verify `len(doc) == 1` in code after rendering, or bump page_h generously during HTML authoring.
- **First-page comparison trap**: comparing two renders by their first page (or by numpy structural equality) misses differences on later pages or when dimensions differ. Compare full-file sha256sums (`sha256sum file1.png file2.png`) — a single hash per file gives the definitive answer. When investigating identical hashes on differently-sized files, check for byte-level identity first: same content, different trim is an image bug, not a comparison bug.