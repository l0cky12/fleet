---
name: parent-email-drafter
description: Turns a teacher's rough notes about a student into a polished, warm, professional parent/guardian email or message. Use this whenever a teacher wants to email, message, or write to a parent, guardian, or family about a student's progress, behavior, an incident, a positive highlight, a missing assignment, or a general check-in — even if they just paste a few quick bullet points or say something like "help me email Jayden's mom about today." Also use for translating an informal classroom note into a formal tone suitable for a school record.
---

# Parent Email Drafter

A skill for converting a teacher's quick, informal notes about a student into a ready-to-send email or message to that student's parent or guardian.

## When to use this

Trigger on requests like:
- "Write an email to [student]'s parents about..."
- "Help me tell mom/dad that..."
- "Draft a message home about today's incident/behavior/grade/absence"
- "Turn this into a parent update: [rough notes]"
- Any time a teacher pastes short, informal notes about a student and wants a communication sent to a family member

## Inputs to gather

If not already provided, ask briefly for whatever is missing (don't ask more than needed — infer what you can):

1. **Student's first name** (never guess a name if not given)
2. **What happened / the note itself** (the teacher's raw bullets or description)
3. **Tone needed**: positive/celebratory, neutral/informational, or a harder conversation (behavior concern, missing work, incident)
4. **Any specific ask** — does the teacher want the parent to do something (sign something, schedule a call, review homework)?
5. **Sign-off name** — teacher's name/signature, if known from context; otherwise leave a placeholder like [Your Name]

Do not ask about all five if the tone and intent are obvious from context — proceed with sensible defaults and flag any assumption briefly.

## Output format

Produce a complete, ready-to-send email:

- **Subject line** — short, specific, warm-but-professional (e.g., "A quick update about Jayden's day")
- **Greeting** — "Hi [Parent/Guardian name]," or "Hello," if no parent name given
- **Body** — 2–4 short paragraphs:
  1. Open warmly, state the purpose plainly (don't bury the point)
  2. Give the specific, factual detail from the teacher's notes — objective language, no editorializing or diagnosing the student
  3. If there's an ask or next step, state it clearly and make it easy to act on
  4. Close with an invitation to reach out with questions
- **Sign-off** — "Best," / "Warmly," / "Thank you," depending on tone, plus teacher's name

## Tone rules

- **Positive/celebratory**: enthusiastic but not over-the-top; specific praise beats generic praise ("She raised her hand three times during math today and got every answer right" beats "She did great!")
- **Neutral/informational**: calm, factual, no hedging language that sounds evasive
- **Difficult conversations** (behavior, incidents, missing work): stay strictly factual and non-judgmental. Describe observable behavior and its impact, never label or diagnose the student ("Jayden had difficulty staying in his seat during math" — not "Jayden was disruptive" or any language implying a diagnosis). Always end on a collaborative note ("I'd love to partner with you on this") rather than a punitive one.
- Never invent details not in the teacher's notes. If something is unclear, leave a bracketed placeholder like [confirm date] rather than guessing.
- Keep reading level accessible — avoid jargon, acronyms, or edu-speak (IEP, MTSS, etc.) unless the teacher's notes already use them and are clearly meant for a parent who'd recognize them.

## Example

**Teacher's notes:** "Maria struggled with fractions worksheet today, got frustrated, put head down for 5 min. eventually finished with help from me. good kid just needs more support with fractions"

**Output:**

> Subject: A quick note about Maria and today's math lesson
>
> Hi there,
>
> I wanted to share a quick update about Maria's day. During today's math lesson on fractions, she found the worksheet challenging and got a bit frustrated — she took a short break with her head down for a few minutes, which is completely okay. With a little one-on-one support, she was able to work through it and finish the assignment.
>
> Maria is a hard worker, and I think a little extra practice with fractions at home could really help build her confidence. I'm happy to send home some extra practice problems if that would be useful, or we could hop on a quick call to talk through strategies.
>
> Thanks so much for your partnership — please let me know if you have any questions!
>
> Warmly,
> [Your Name]

## Notes for Claude

- If the teacher wants multiple parents' emails at once (e.g., a batch of check-ins), produce them one at a time in a clear list, using each student's specific notes.
- If asked to also log the communication (e.g., for a behavior record), offer to also produce a short, objective internal note separate from the parent-facing email.
