# Office Productivity Profile Build: Gates, Audit, and Notifications

Worked example from the `office-productivity` profile build (2026-07-25).

## Staged Review Process

The user wanted to see and approve every layer before it was committed:

| Layer | What was shown | Approvals |
|---|---|---|
| 1. Proposal | Profile name, model, toolsets, design rationale, skill audit table | 1 |
| 2. Drafts | Full SOUL.md, full config.yaml | 1 |
| 3. Skill | Full umbrella SKILL.md | 1 |
| 3b. Revision | Changed SOUL.md/skill for drafts-only, Matrix notify, inbox org | 1 |
| 4. Build | Profile created, files written, validation run | — |

Total: 4 approvals across 5 layers (one revision round). Never skip or combine.

## Skill Audit Table

From source profiles `professional-email-writer` (80+ skills) and `workspace-support-assistant` (7 skills):

| Skill | Source | Verdict | Rationale |
|---|---|---|---|
| `google-workspace` | workspace-support-assistant | **NEEDED** | Backbone for Gmail, Calendar, Sheets, Docs — covers 4 of 6 domains |
| `professional-email-writing` | professional-email-writer | **NEEDED** | Core email drafting workflow, tone guidance, writing quality |
| `xlsx` | professional-email-writer | **NEEDED** | Spreadsheets are a named domain; local .xlsx with formulas, charts |
| `docx` | professional-email-writer | **NEEDED** | Document writing is a named domain; local .docx reports/memos |
| `humanizer` | professional-email-writer | **NEEDED** | Writing quality: remove AI-isms, fix voice (GitHub: blader/humanizer, MIT) |
| `gmail-draft-only` | professional-email-writer | **REDUNDANT** | Wrapper over google-workspace gmail send --draft; same capability |
| `email-composer` | professional-email-writer | **REDUNDANT** | Replaced by professional-email-writing |
| `gog-email-draft` | professional-email-writer | **REDUNDANT** | Requires gog CLI not available; replaced by professional-email-writing |
| `calendar-review` | workspace-support-assistant | **REDUNDANT** | Thin wrapper over google-workspace calendar list |
| `email-search-summarize` | workspace-support-assistant | **REDUNDANT** | Thin wrapper over google-workspace gmail search |
| All Apple, GitHub, creative, media, ML, dev skills (70+) | professional-email-writer | **OFF-SCOPE** | Not in office productivity domains |
| `nano-pdf`, `ocr-and-documents`, `pdf`, `powerpoint` | professional-email-writer | **OFF-SCOPE** | Not in stated domains |
| `workplace-troubleshooting`, `specialist-handoff` | workspace-support-assistant | **OFF-SCOPE** | Advisory/IT triage, not office document work |

Result: 80+ → 5. No bloat.

## Safety Gates Rationale

The user specified hard rules upfront:

- "Never send an email without approval" → hardened to **never send at all**, drafts only
- "Never create/modify/cancel a calendar event without approval" → manual approval for all calendar mutations
- "Never delete or overwrite spreadsheet data without approval" → manual approval for writes
- "Never approve or place purchases" → research-only, flag management-approval language
- "Do current web research before giving price/availability info" → cite source URL + retrieval date

The user also refined after seeing the proposal:
- "Fix so it will not send email but just write a well-formatted draft that sounds like I wrote it but you fix grammar and spelling" → drafts-only enforcement, voice preservation, humanizer for quality
- "Automatically notify me via Matrix if anything really important happens" → enabled `messaging` gateway toolset (but note: `messaging` is not a valid `platform_toolsets.cli` entry — Matrix notifications require gateway-runtime platform_toolsets, not CLI platform_toolsets)
- "Help me organize my emails" → added inbox labeling/archive/sort workflow with user approval

## `.env` Secret Handling (Pitfall Documented)

During this build, `patch` was used to clean up a `.env` line. The Hermes secret-redaction system replaced the full API key with its display-only truncated form (e.g., `sk-or-...5834`). This broke the smoke test with HTTP 401.

**Fix:** Use `grep` to fetch the key from the source `.env` and append it to the target file fresh:
```bash
grep OPENROUTER_API_KEY /home/liam/.hermes/.env >> /home/liam/.hermes/profiles/<profile>/.env
```
Or use Python/`sed` to edit `.env` lines without triggering the redaction system. Last occurrence in `.env` wins, so appending is safe.

## Notification Workflow

The profile should notify via the gateway platform when it discovers:
- An urgent or time-sensitive email in inbox
- A scheduling conflict or double-booking
- A missed or imminent deadline
- A task failure or error needing user attention

Keep notifications brief: one sentence stating what's important and why. These are delivered via the `messaging` tool, which is only available when the profile runs under a gateway platform (Matrix, Telegram, etc.).
