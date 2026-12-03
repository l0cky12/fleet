---
name: reframe
description: "Find the right terms to describe what the owner wants to build."
disable-model-invocation: true
---

<!-- Adapted from pstack-claude/reframe (MIT), © 2026 Lauren Tan and Michael Denyer. -->

Teach the owner the expert words for what they want built, so they can ask an agent for it precisely. Start from their own words and files (the request, the repo, `AGENTS.md`, machine notes), not a summary.

If the description could mean more than one problem, list the two or three it could be. Give each the one term that names it and the sign that tells it apart. Pick the likeliest and say why.

Then:
1. Give 5 to 8 terms, ranked by how much each would change what gets built. For each: the word, its meaning in one plain sentence, the part of their description it names, one real project, paper, or system that uses it that way with a link, and the phrase to ask an agent for.
2. Name one or two neighboring fields that solved the same shape of problem under other names, only if step 1 did not settle it. Say what carries over and where the comparison breaks.
3. Name what they did not mention but should care about. Flag anything touching logins, permissions, money, or other people's data, since that changes the size check in the global rules.
4. Rewrite the request with the new words, in plain language, ending with one "Done means:" sentence the owner can check by trying it for a minute.

Open every link and confirm it uses the term that way. Cut any citation you cannot confirm. For family-facing or school content, keep the rewrite free of jargon and spell out any acronym. Keep student names, grades, IEP or 504 details, health details, and family contact info out of the reply.

If the owner then wants the brief tightened into a task, hand it to [sharpen](../sharpen/SKILL.md).
