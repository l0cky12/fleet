# Researching Public Figure Quotations / Statements

A multi-source pattern for verifying what a public figure has said, written, or claimed — works when primary sources (books, interviews, articles) are behind paywalls, bot protection, or out of print.

## Source Hierarchy (most to least authoritative)

1. **Published books / autobiography** — quote the published text directly
2. **Magazine/newspaper interview transcripts** — fan wikis often preserve the full transcript
3. **News articles quoting the figure** — second-hand but verifiable via multiple outlets
4. **Forum / aggregator reproductions** — user-posted quotes; treat as unverified until cross-referenced
5. **Social media / video clips** — useful for tone/context, but transcript may be incomplete

## Effective Extraction Pipeline

### Step 1: Search with topic-specific queries
Use Brave Search with varied query formulations:
- `"public figure" topic keyword interview`
- `"public figure" quote "exact phrase"`
- `"public figure" "direct quote fragment"`

Fan wikis (e.g., `manson.wiki`, `nme.com`, `songfacts.com`) are gold mines — they transcribe full interviews and are rarely bot-protected.

### Step 2: Find the primary source through fan/enthusiast wikis
Fan-run wikis often preserve interview transcripts that news sites have since paywalled. Look for:
- Interview date + publication name (e.g., `Interview:1998/December_Attitude`)
- Full Q&A transcripts with minimal editorializing
- Multiple interview sources indexed by year

### Step 3: Use unique-phrase search for book excerpts
Search for unique multi-word phrases from a book to find where they've been quoted:
```bash
curl -sL "https://search.brave.com/search?q=%22unusual+phrase+from+book%22+%22author+name%22" \
  -H "User-Agent: ..."
```
This surfaces study guides (BookRags, SparkNotes), reviews, and forum discussions that reprint the text — useful when the book itself is behind a paywall.

### Step 4: Extract from Google Books previews
When a book has a Google Books preview, check:
```
https://books.google.com/books?id=<book-id>&pg=PA<page-number>
```
The rendered HTML may contain snippet text in structured data or plain text near the page content.

### Step 5: Use forum/aggregator sites as fallback
For heavily quoted content (e.g., a controversial book chapter), forums often reproduce the full text:
- `ar15.com` — low bot protection, posts often preserve exact text
- `reddit.com` (try `old.reddit.com` JSON API) — `/thread/<id>.json` yields structured data
- `imgur.com` — image-based reproductions; metadata available via JSON in page source

### Step 6: Cross-reference the figure's own explanation
When a quote is controversial, search for interviews where the figure **explains** what they meant:
- `"public figure" explains "topic" quote interview`
- `"public figure" "I was playing with the subject"`

### Step 7: Verify the surrounding context
A quote without context can be misleading. Always try to find:
- The question that prompted the statement
- Whether the statement was serious, sarcastic, or performative
- Whether the figure later clarified or recanted

## Common Pitfalls

1. **Treating a forum post as authoritative.** Forum users may paraphrase or embellish. Always trace back to the original publication or a reliable transcript.
2. **Ignoring the date.** A figure's views may change over decades — timestamp every quote.
3. **Assuming intent from text alone.** Performers, comedians, and provocateurs (e.g., Marilyn Manson, Howard Stern) often speak in character. The surrounding interview Q&A is essential to gauge tone.
4. **Missing the "coda."** Many controversial lists/rules end with a self-deprecating coda (e.g., "I've broken every single one of these rules") that completely changes the meaning when omitted.
5. **Stopping at one source.** A statement on a fan wiki may be incomplete or misattributed. Require at least two independent sources before reporting as confirmed.

## Verification Checklist

- [ ] At least two independent sources agree on the exact wording
- [ ] The quote is timestamped (year, ideally month/publication)
- [ ] The surrounding context (question asked, tone, character/persona) is captured
- [ ] The source is identified (book title, magazine, interview, social media post)
- [ ] Any coda/disclaimer by the speaker is included in the report
