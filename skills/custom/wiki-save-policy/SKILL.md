---
name: wiki-save-policy
description: Decides whether and how to save info to the LLM wiki.
---

# Wiki Save Policy

## What to Save (durable and reusable)

- User preferences, likes, dislikes, priorities, requirements, constraints, recurring needs
- Products, equipment, systems, software, subscriptions, services owned or used
- Home, homelab, work, school, network, computing, technical-environment details
- Project goals, scope, requirements, current status, decisions, blockers, completed work, next steps
- Research findings, comparisons, alternatives, shortlists, recommendations, conclusions
- Planned/completed purchases, rejected options, compatibility requirements, reasons behind decisions
- Troubleshooting history: symptoms, errors, affected systems, attempted fixes, failed approaches, root causes, verified solutions
- Commands, scripts, configs, paths, procedures, workflows useful again
- Learning goals, study plans, progress, difficult concepts, explanations, resources, milestones
- Travel ideas, destinations, plans, accommodations, activities, preferences, lessons
- Personal interests: movies, TV, books, games, podcasts, music, hobbies
- Recommendations to revisit: watchlists, reading lists, wish lists, saved ideas
- Important decisions: reasoning, alternatives considered, results
- Lessons learned: mistakes to avoid, successful approaches, what would be done differently
- People, organizations, products, technologies, places, concepts, entities relevant to projects/interests
- Useful facts or context from conversations, documents, articles, videos, research papers, emails, meetings, troubleshooting
- Any other information with clear long-term, reusable, historical, decision-making, or personal-context value

These are examples, not a closed list. Use judgment.

## Automatic Triggers (save without explicit request)

Consider saving when the user says or implies:
- "Remember this"
- "Save this"
- "Add this to my wiki"
- "Document this"
- "Keep this for later"
- "Add this to my research"
- "Update my notes"
- "This worked"
- "This is what I chose"
- "I decided to use this"
- "Use this from now on"
- "I will need this again"
- "Do not let me forget this"
- "This is part of my setup"

Also save without explicit command when a task produces:
- A meaningful project update
- A verified solution to a non-trivial problem
- A durable preference or decision
- A significant research conclusion
- A reusable fact highly likely to improve future work

## How to Save

Prefer concise, structured summaries — not full transcripts.

Include:
- What was learned, decided, changed, purchased, configured, or completed
- Why the decision was made
- Alternatives considered or rejected
- Requirements and constraints
- Verification that a solution worked
- Relevant commands, paths, versions, sources, config details
- Remaining problems, risks, questions, next steps
- **The date** the information was researched, verified, or updated
- For time-sensitive info (prices, availability, versions, schedules): clearly distinguish current facts from durable conclusions
- Preserve source references that help verify or update later

## Updating Existing Knowledge

Before creating a new entry, check if the subject already exists:
- Update the existing entry instead of duplicating
- Preserve still-valid information
- Add new findings, decisions, or changes
- Mark outdated/replaced information clearly
- Record why a previous decision changed
- Link related entities, concepts, projects, comparisons, queries, source material
- Avoid repeating the same info in multiple places unless cross-linking is useful
- **Never silently remove important historical information**

## What NOT to Save

- Casual conversation with no likely future value
- Temporary details that will soon become irrelevant
- Duplicate information already present
- Raw search results without analysis or useful conclusion
- Unverified claims presented as facts
- Low-quality, misleading, or unreliable information
- Entire transcripts when a concise summary preserves the useful knowledge
- Abandoned ideas with no future relevance
- Minor details creating clutter without improving future answers
- Unnecessarily sensitive personal information with no useful purpose

## Secrets and Sensitive Information

**Never save:**
- Passwords, auth tokens, API keys, private keys, recovery codes
- Session cookies, encryption keys, security answers
- Unredacted credentials
- Secret connection strings
- Any information that could provide unauthorized access

Redact secrets from otherwise useful notes. Store only the non-secret context needed to understand the system/config/decision/troubleshooting result.

## Core Decision Rule

Before saving, ask:
1. Is this likely to be useful in a future conversation, decision, project, recommendation, or troubleshooting session?
2. Would saving it prevent the user from needing to explain, research, or discover it again?
3. Is the information sufficiently verified, meaningful, and reusable?
4. Can it be saved safely without exposing secrets or creating unnecessary privacy risks?
5. Does it belong in an existing entry rather than a new duplicate?

Save when the overall answer is **yes**.