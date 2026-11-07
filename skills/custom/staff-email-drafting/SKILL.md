---
name: staff-email-drafting
description: Emails to non-IT staff (teachers) — direct, warm, brief.
---

# Staff Email Drafting

Draft workplace emails to non-IT staff within the same organization (teachers, admin assistants, paras, office staff, department heads). Tone sits between vendor (formal) and IT-colleague (casual) — professional but conversational, respectful but not stiff.

Do NOT use for:
- IT team colleagues → `internal-email-drafting` (casual tone)
- External vendors, MSPs, partners → `vendor-email-drafting` (formal tone)
- Purchase requests to IT supervisors → `internal-email-drafting`

## When to Use

- User says "email <teacher> about <IT thing>"
- User says "draft a message to <non-IT staff>"
- Logistics/coordination email to a staff member (printer setup, room info, device delivery, supply check)

## Tone Guide

| Dimension | IT Colleague | Staff (THIS) | Vendor |
|-----------|-------------|-------------|--------|
| Formality | Casual | Professional-conversational | Formal |
| Contractions | Yes | Sparingly | No |
| Sentence length | Short | Short-to-medium | Medium |
| Warmth | Friendly | Warm-but-brief | Neutral |

**Target register:** "like talking to a coworker but still professional." Plain English, no flourishes, no over-polite framing.

## Standing Conventions (always apply)

- **Salutation:** Ms. / Mr. LastName (standing user preference, do not use first names)
- **Closing:** `From,` then `Liam Decareaux` on the next line
- **No lone "Thanks" line** before the signature block. Liam asked for it removed; go straight from the last body sentence to `From,`. "Thanks," only when it reads as part of a sentence.
- **Morning greeting:** when the email is being sent in the morning, open with `Good Morning Mr./Ms. <LastName>,` instead of a bare name line. Liam's standing correction (Mr. Henry draft).
- **Subject:** Short, reflects the action needed (e.g. "1st hour room?", "Printer setup")
- **Draft only — never send.** Present as copy/paste-ready text for the user to review and send.

## Procedure

### 1. Clarify what's being communicated

Get: recipient name, what action you need from them OR what information you're delivering, any known time constraints (e.g. "before 1st hour").

### 2. Use conditional structure for logistics/coordination asks

Liam's preferred pattern for requests: **"I can do X. Y is what I need to know."** — state what you're doing, then the one thing you need from them. Direct cause-and-effect, no over-polished framing.

| Avoid | Use |
|-------|-----|
| "I'm getting your printer set up. Which room will you be in?" | "I can set up your printer, but I need to know which room you'll be in for 1st hour." |
| "I'd like to confirm which room you'll be in for 1st hour so I can set up a printer." | "I can set up your printer. What room will you be in for 1st hour?" |
| "Could you confirm which room..." | "What room are you in for 1st hour?" |

Directness rule: say what you can do for them first, then state the single piece of info you need. That turns the request into a helpful action + minor ask, not just a demand.

### 3. Write the draft

```
Subject: <plain summary>

Ms./Mr. <LastName>,

<1-3 sentences. For asks: conditional structure. For info: straight to the point.>

Thanks,

From,
Liam Decareaux
```

Body rules:
- One ask per email. If multiple, label them ("Two things:")
- Plain verbs: "setup" over "configure", "tell me" over "inform me"
- No closing pleasantry line. The signature block follows the last body sentence directly.
- No exclamation marks, no emoji, no "Happy to help" or "Let me know if" filler

### 4. Present and iterate surgically

Show the draft. If the user dislikes a specific phrase, ask "which part?" or offer alternatives for that sentence only — do not rewrite the whole draft. The user will iterate on specifics and gets frustrated when the whole thing changes each time.

### 5. Run through unslop if the user asks

After the draft is finalized, run it through the `unslop` skill if Liam says "use unslop" or "make it sound human/less AI."

### 6. If user says "put it as the draft" — create actual Gmail draft

When the user says "put it as the draft" or "create the draft in Gmail" after reviewing the text:

1. Use the `google-api-direct` skill's Gmail API workflow to create an actual Gmail draft.
2. Work token at `/home/liam/.hermes/google_token_work.json` has `gmail.modify` scope — this supports `users.drafts.create`. Use the token's stored scopes, never hardcode a scope list that may differ.
3. For a plain-text new message (not a reply), use `EmailMessage` from Python stdlib (`email.message`), not `MIMEText`/`MIMEMultipart`:
   ```python
   from email.message import EmailMessage
   import base64
   msg = EmailMessage()
   msg["To"] = "recipient@example.com"
   msg["Subject"] = "Subject line"
   msg.set_content("Body text")
   raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
   draft = svc.users().drafts().create(userId="me", body={"message": {"raw": raw}}).execute()
   ```
4. Verify with a `users.drafts.get` read-back before claiming completion.
5. Still never send — only create the draft.

## Pitfalls

- **Over-polished framing.** "Could you confirm," "I'd appreciate it if," "I'm getting your X set up" — the user rejects these. State the action and the needed info plainly.
- **Vague progress statements.** "I'm working on" / "I'm getting" / "I'm taking care of" without saying what you actually need. Name the condition: "I can do X once I know Y."
- **Rewriting the whole draft on every edit.** The user wants targeted changes to specific phrasing, not a full re-spin of tone. If they say "I don't like this one line," change that one line and ask if it works.
- **Going too casual.** This is NOT internal-email-drafting. Teachers/staff are not IT colleagues. Avoid "yep," "hey," "cool," or anything that reads as buddy-buddy.
- **Going too formal.** Also not vendor-email-drafting. Avoid "I am writing to request," "kindly," "at your earliest convenience." The sweet spot is direct + warm + brief.
- **Dropping salutation convention when casualizing.** Ms./Mr. LastName stands regardless of tone adjustments.
- **Skipping the reason.** For logistics emails, always state WHY you need the info. "I can set up your printer" — now they know what's in it for them and why you're asking.
- **Sending the draft.** Never send. Present as copy/paste text only.

## Related

- `internal-email-drafting` — IT colleagues, casual tone. Do not confuse the audiences.
- `vendor-email-drafting` — external, formal tone.
- `unslop` — optional post-processing to cut AI tells.