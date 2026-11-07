---
name: internal-email-drafting
description: |
  Use when drafting work emails to internal IT colleagues at the same org (NOMMA K-12 team). Casual tone.
  Triggers: /humilzer, /internal-email, "draft an email to <coworker>", "make it less formal", "casualize it".
---

# Internal Email Drafting

Draft workplace emails to colleagues within the same organization (NOMMA IT team members, coworkers) — purchase requests, coordination messages, status updates, asks. Covers the user's preferred casual tone for internal communication.

Do NOT use for: external vendors, MSPs, partners, or customers — use `vendor-email-drafting` for those.

## When to Use

- User says "draft an email to <colleague>" where the domain matches the user's org
- User says "put a draft email in my work email"
- User says "use the humilzer skill" or "humilizer" or "make it less formal" or "casualize it"
- Purchase requests to a supervisor/colleague for IT gear
- Internal coordination or status messages

Do NOT use for:
- External vendors, MSPs, or partners — use `vendor-email-drafting` for those (if that skill doesn't exist yet, handle MSP contacts known by first name with the direct-follow-up tone in § Follow-up emails to MSP contacts)

## Procedure

### 1. Gather the details

Get: recipient name, what's being requested/asked, key facts (link, price, quantity, justification), and whether this is a new request or a follow-up.

### 2. Choose tone

**Default tone for internal colleagues: casual/informal.** Contractions, shorter sentences, plain spoken language. The user explicitly prefers "less formal" for internal emails. Do NOT default to the formal vendor tone.

Keep these formal conventions regardless of tone:
- Salutation: **Mr. / Ms. LastName** (standing user preference, do not use first names in salutation)
- Closing: **From,** then **Liam Decareaux** on the next line

### 3. Build the draft

```
Subject: <plain summary of the ask>

Mr. <LastName>,

<short body with plain language and contractions>

<Link if relevant>

From,
Liam Decareaux
```

Body rules:
- Contractions: "it will" to "it'll", "I would like" to "I'd like", "we would" to "we'd"
- Shorter sentences. One idea per sentence.
- Plain spoken language: "I'd like approval to buy..." not "I am writing to request approval for the procurement of..."
- Keep the facts (watt math, runtime, price, rationale) — just say them plainly
- Label the ask upfront if it's a purchase request

### 4. Present as draft only

Always label as "Draft only — not sent." These drafts are never sent by the agent; the user reviews and sends manually.

### 5. Iterate on specific edits only

If the user asks for tone/format changes, apply the specific edit. Do not rewrite the whole draft.

### 6. Follow-up emails (user already asked once)

When the user is following up on a request they already sent, use a shorter pattern:
- Subject: **same or brief follow-up** (e.g. "DC05 to DC02 migration timeline")
- Opener: **"Following up on the <X> request. I still need <Y> from you."** — assumes recipient has context from the first email
- Body: bare minimum — state the pending ask, then the scope (one sentence each)
- Closing: offer help and offer to resend details if the original was lost
- Do NOT re-introduce the full context or explain the problem from scratch

```
Subject: DC05 to DC02 migration timeline

<FirstName>,

Following up on the <X> request. I still need <Y> from you.

<One-line scope of the work>.

Let me know if you need my help with anything, or if you want the details again.

From,
Liam Decareaux
```

If no `vendor-email-drafting` skill exists and the recipient is an MSP/vendor contact addressed by first name:
- Use first-name salutation (no Mr./Ms.) — the user addresses MSP contacts they know by first name
- Keep the body direct and neutral — NOT casual (no contractions), NOT formal (no "kindly"), just plain
- Default to the follow-up pattern above
- The tone sits between internal casual and vendor formal: direct sentences, no pleasantries beyond the closing, no "please" in the ask unless it's a favor, not a business obligation

## Infrastructure boundary — this skill produces TEXT only

This skill generates the text content of an internal email. It does NOT create Gmail API drafts — the orchestrator profile creates those using its own `google_token_work.json` credentials (ldecareaux@nomma.net, gmail compose scope). When the user asks to "put this in my work email," the split is:

1. Generate the draft text via this skill's procedure (or directly when conventions are loaded).
2. Orchestrator creates the Gmail draft via Python googleapiclient: probe (list drafts to confirm credentials), create (MIMEText → raw base64), read back to verify draft exists with correct To/Subject.
3. Show the final draft text + verification confirmation to the user. Never send; never forward to another agent for placement.

The work-email-manager profile does NOT have Gmail API access — any attempt to dispatch API-level draft creation to it will silently fail. Do NOT route beyond text generation.

## Pitfalls

- **Using vendor-email-drafting for internal emails.** That skill excludes internal team messages and defaults to a formal tone. Route internal emails here instead.
- **Going too formal.** Internal emails should not sound like vendor correspondence. Default to casual body, keep the Mr./Ms. salutation.
- **Dropping the Mr./Ms. convention when casualizing.** The salutation convention stands. Only the body tone changes.
- **Sending.** Never send. The user reviews drafts and sends manually.
- **Re-slopping on small edits.** If the user says "change this one sentence," edit that sentence — do not re-casualize the whole draft.
- **Writing a full email for a follow-up.** When the user has already asked once and is following up, the email should be 3-5 lines max. The recipient has context from the first email — do not re-state the background. If the draft gets longer than that, the user will say "too long, shorten it."
- **Skipping the link or justification.** Research facts (price, model, link, runtime math) are the point of a purchase-request email. Keep them in plain language, don't drop them for brevity.

## Related

- `vendor-email-drafting` — formal tone, external/MSP/vendor recipients. Does not yet exist in the library — if you need it and it's not there, use the MSP-contact-with-first-name convention in § Follow-up emails to MSP contacts above instead.
- `staff-email-drafting` — teachers/non-IT staff, professional-conversational tone
- `unslop` — run the final draft through unslop if the user wants it to sound more human.