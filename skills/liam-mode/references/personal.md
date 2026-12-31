# Liam's settings

Personal choices that the shipped workflow keeps out of its core. Another owner replaces this file or overrides entries in `~/.config/liam-mode/overrides.md`.

## Models

GPT-6.3 Astra is the only OpenAI model Liam uses. Never assign any other GPT model, even as a fallback.

| Assignment | Model | Effort |
| --- | --- | --- |
| Bounded lookup, log triage or mechanical edits | GPT-6.3 Astra | medium |
| Routine implementation and focused regression tests | GPT-6.3 Astra or Claude Sonnet 5.5 | medium |
| Architecture, difficult diagnosis or cross-service changes | GPT-6.3 Astra or Claude Opus 5.6 | high |
| Independent correctness review | Opus 5.6 for GPT authors, Astra for Claude authors | high |
| High-risk review, races, migration recovery or subtle regressions | Astra and Opus 5.6 on distinct questions | xhigh |
| Reproduce behavior on the actual target | Astra or Sonnet 5.5 with target access | high |
| Swarm workers | Astra, medium | medium |
| Arena runners | Opus 5.6 and Astra, one of each at least | high |
| Interrogate adversaries | Opus 5.6 and Astra | high |

For other authors use either flagship.

## Tools Liam asks for by name

Use Council or Sol Loop only when Liam requests it. Never stack duplicate panels.
