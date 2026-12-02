---
name: no-slop-ui
description: Use when building or restyling any user interface, such as a web page, dashboard, app screen, or component, so it does not look AI-generated. Also use when a screen already looks generic and needs taste applied.
---

# no-slop-ui

Screens built by agents drift toward the same look: a purple gradient, glass
cards, a glowing button, Inter everywhere, a row of three identical feature
cards. A person can spot it in one glance. This skill gives you rules and a
way of working that produce a screen with taste instead.

Work in passes. Each pass changes one thing about the screen, and each pass
ends with a screenshot you actually look at. Do not open the file and scatter
styles everywhere at once.

## The tells: never ship these

Each of these is a fingerprint of AI-built UI. If a screen has one, fix it
before anything else.

1. Purple-to-blue or purple-to-pink gradients, on anything.
2. Glass panels: `backdrop-filter: blur()` cards floating over a blurred
   background.
3. Glow and bloom: box-shadows in a brand color, glowing buttons, neon
   accents on dark backgrounds.
4. Gradient text, except a real brand logotype that already used one.
5. A rounded icon tile centered above every heading. This is the single
   loudest tell.
6. Cards inside cards: a grid of shadowed boxes, each containing more
   shadowed boxes.
7. Inter, Roboto, or system-ui as the whole identity of the page.
8. Low contrast: gray text on a gray background, or 12px labels at 40%
   opacity.
9. The same card layout repeated down the page with only the words changed.
10. Emoji used as icons, or a different emoji pasted into each card heading.
11. Decorative blob shapes or abstract mesh gradients behind the content.
12. Rounded-everything: every radius the same large value on every element.

## Typography

- Pick one typeface with character and one workhorse. Use the workhorse for
  body text and UI, the character face for headings or numbers. Two is
  enough; three is a warning.
- Never let Inter or Roboto be the only font on a page. If you must use one
  as the workhorse, the headings carry the identity instead.
- Set a type scale before styling anything, for example 13, 15, 17, 22, 30,
  44 px, and use only those sizes. Sizes picked one ad hoc at a time always
  disagree with each other.
- Body text at 15 to 17px with line height 1.5 to 1.7, and a line length of
  60 to 75 characters. Nothing reads well wider.
- Headings get tighter letter and line spacing than body text. Display-size
  headings can go down to 0.9 line height.
- Use weight for hierarchy before you use size or color. Regular and semibold
  are usually all you need; bold body text is heavy-handed.
- Never fake small caps, letter-spacing on body text, or justified text.

## Color and contrast

- Choose one accent color and one background scheme first. Everything else
  is a tint, shade, or the accent at different opacities.
- Body text meets WCAG AA at minimum: 4.5 to 1 against its background.
  Check it, do not eyeball it.
- Dark themes are not gray-on-gray soup. Text sits near the top of the
  contrast range; large empty areas stay truly dark, not washed-out.
- Grays: pick a tint that leans toward the brand color or stays neutral, and
  stay consistent. Warm grays and blue grays on the same page look like a
  mistake.
- Never color body text in the accent color. Accent is for actions, links,
  and small highlights.
- One color does one job. If red is an error, it is not also a decoration.

## Layout

- Pick one spacing unit, for example 4px, and use multiples of it. Gaps that
  differ by 3px here and 7px there read as sloppiness even to people who
  cannot name why.
- Group related things with space, not boxes. Reaching for a bordered card
  is the lazy default; whitespace groups better and costs nothing.
- Align to a grid. Left edges of text, icons, and controls in one section
  match. Mixed left edges within a column is a tell.
- Vary the page's rhythm. Three identical columns, then three more identical
  columns, reads as filler. Change column counts, widths, or treatments
  between sections.
- Every interactive element looks pressable or clickable. If two things look
  identical and only one is a button, that is a bug, not minimalism.
- Empty states, loading states, and error states are designed, not after
  thoughts. A blank gray box where a list will be is unfinished.

## Details

- Consistent radius: small for inputs and buttons, larger for containers,
  never a full pill on one and 4px on its sibling without a reason.
- One shadow language. Either flat with borders, or soft shadows, not both
  mixed. Shadows never come in neon.
- Icons come from one set, at one weight, at one stroke width. Mixing
  outline and filled icons of different families is a tell.
- Focus states exist and are visible. So do hover and active states. A
  control with no pressed feedback feels dead.
- Real content in screenshots and mock data. `Lorem ipsum` and `John Doe`
  placeholder never ships.
- Numbers line up, dates in one format, units in one style. Tables betray
  carelessness faster than anything else.
- Animation is short and settles: 150 to 250ms, one easing curve reused.
  Entrance animations for everything, on every load, is a tell.

## Copy

- Write the interface words yourself: button labels, empty states, errors.
  Default strings like "Welcome! 👋 Here's what I can do for you" are a
  tell in themselves.
- Sentence case everywhere unless the product is already title case.
- Buttons say the action: "Save changes", not "Submit" or "Click here".
- Empty states say what will appear and what to do, in one or two lines,
  without exclamation marks.
- Error messages say what happened and the next step. "Something went
  wrong" is a bug in the copy.
- No filler in microcopy. "Easily", "seamlessly", "powerful", and
  "supercharge" are marketing words; leave them out of interfaces.

## Imagery

- No AI-generated hero images of glowing abstract shapes, robots, or
  floating 3D blobs. If a screen needs an image, use a real screenshot of
  the product or a plain diagram.
- Illustration style stays consistent across the page. One mascot drawn in
  two styles is worse than no mascot.
- Icons never substitute for content. A wall of icon tiles with short
  captions is a landing-page tell, not a design.

## DESIGN.md

Keep a `DESIGN.md` at the root of the project you are styling. It is the
contract every screen follows, and you write it before the first pass:

- Typefaces and the type scale, with actual sizes.
- The palette: background, text, muted text, accent, borders, each with its
  value.
- The spacing unit and the standard container widths.
- Radius and shadow rules.
- What the product is, in two sentences, and who reads the screen.

When you change a shared style while working, update DESIGN.md in the same
commit. If a screen breaks a rule in DESIGN.md, either fix the screen or
change the rule on purpose and say why in the file.

## The passes

Run them in this order. One concern per pass.

1. **Structure.** Get the information onto the page in the right order with
   correct spacing groups and alignment. No colors yet beyond black on
   white.
2. **Typeset.** Apply the type scale, line heights, and measure. Read a
   paragraph out loud to yourself; if the line length annoys you, fix it
   here.
3. **Colorize.** Apply the palette, contrast-check the text, and kill any
   gradient or glow that crept in.
4. **Details.** Radii, shadows, icons, hover and focus states, empty and
   loading states.
5. **Critique.** Screenshot the screen at phone and desktop widths. Walk it
   against "The tells" list above and the rules here, and name every rule
   it breaks. Fix them, then screenshot again. Repeat until you cannot name
   a broken rule.

## Done check

Before you call the work done, all of these are true:

- No item from "The tells" list appears on any screen you touched.
- Body text passes contrast, checked against the actual hex values.
- The type scale in DESIGN.md is the only set of sizes on the page.
- Spacing snaps to the unit everywhere you can see.
- Empty, loading, and error states exist and are designed.
- The last screenshots went through the critique pass, and you fixed what
  you found rather than explaining it away.
