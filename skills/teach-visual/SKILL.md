---
name: teach-visual
description: "Teach a topic, change, or system as one self-contained HTML page built for ADHD readers: short color-coded cards, a step-by-step diagram, real command output, and a focus mode. Use for 'teach me X', 'explain X visually', 'make me a page about X'."
---

<!-- Adapted from pstack-claude/teach (MIT), © 2026 Lauren Tan and Michael Denyer. -->

# Teach visual

Explain what a thing is, how it works, and why it is built that way, as one HTML page the reader opens in a browser. The goal is that they understand it. You change nothing else.

The page is the reply. Do not also paste the explanation into chat.

## Steps

1. Pick the three things the reader should leave understanding. Choose them from why they are asking (new to it, about to change it, reviewing it, debugging it) and what they already know, read from the conversation. Skip what they know. Put depth where their question is.
2. Get evidence before you write.
   - Code, a change, or a service: read the real files and run it. If `how` and `why` are installed, run both in parallel and weave in what they find. Keep `why`'s hedges ("probably", "inferred") word for word.
   - A general concept: write from what you know, then run every command you plan to show. Paste real output, trimmed. Never invent output.
3. Write the explanation.
   - Start with a plain definition: name the thing, say what it is in general terms, give its common name.
   - Then tie it to the case in front of you and build from there: how it works, why, the edge cases.
   - Explain the idea so it clicks: the problem it solves, then the mechanism. Name the concrete mechanism, not a metaphor.
   - One name per concept. Keep it everywhere.
   - Anything with three or more moving parts gets the step-through diagram in the template: one SVG where each step adds one part and the new part is highlighted. Do not draw all parts at once.
   - Do not print framing labels ("TL;DR", "the key insight", "at its core"). No quizzes, no "pause here", no flagging a part as hard.
4. Build the page.
   - Copy `template.html` (in this skill's folder) to `~/teach/<topic-slug>.html`, or to the path the user names. Create the folder if needed.
   - Replace every TODO, repeat or delete the patterns, and delete the template comments. Keep the CSS and script untouched.
   - Use 4 to 7 cards. The whole page reads in about five minutes. Put that estimate in the top chip.
5. Check it.
   - Run `python3 -I <this skill's folder>/check_page.py <page>`. Fix every failure and run it again until it says OK.
   - Look at it. Render it at about 390 px wide and about 1000 px wide with whatever the host gives you (a preview tool, a browser tool, a headless screenshot). Look for horizontal scroll, clipped diagram labels, and a step that adds more than one part.
   - Click through the diagram steps if you can.
6. Reply with the link or absolute path, the answer in one or two sentences, and two or three threads the reader could ask about next. If an Artifact tool is available, publish the page and give that link too. Do not report what you did.

## Page rules for ADHD readers

- One idea per card. A paragraph is at most 3 sentences and 45 words. A card is at most 120 words outside `<details>`. Depth goes in `<details>`.
- Every card has the same shape: a number badge, a plain heading that says what the card tells, then content. Color and badge shape both differ per card, so color is never the only cue.
- Show before you tell. Put the diagram, real output, or a concrete example ahead of the paragraph that explains it.
- Predictable and calm. Nothing moves on its own: no autoplay, no carousels, no pop-ups. The only motion is a 250 ms fade, and reduced-motion turns it off.
- The reader controls the load: focus mode dims every card but the one on screen, and bigger text bumps the size. Both are in the template and remember the choice.
- Skim test: someone who reads only the headings, the diagram, and the first sentence of each card should get the gist.
- The palette in the template already passes 4.5:1 contrast in light and dark. If you add a color, check it.
- One file. No outside fonts, scripts, images, or stylesheets. It must work offline.

## Writing rules

Run every line of text through the `pstack:unslop` skill if it is installed, in plain spoken English, the way you would explain it to a colleague. Be tight, not terse. Normal sentence case. No em dashes or en dashes (the checker fails them). Keep each sentence to one or two commas. No mirror sentences ("A without B, or B without A"). No tidy closers ("the rest follows").

## Files

- `template.html` is the page shell: styles, the focus and text-size controls, the progress bar, the step-through diagram, and copy buttons.
- `check_page.py` fails a page that has a TODO, a leftover comment, an outside file, a long paragraph, a dash, or an unlabeled diagram.
- `examples/dns-basics.html` is a finished page for "explain the basics of DNS". Open it to see the target.
