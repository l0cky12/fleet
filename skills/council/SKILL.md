---
name: council
description: Use when asked for council on any topic.
---

1. Give the same question and evidence to the latest Opus, GPT Sol and GPT Astra. Request independent, parallel, read-only recommendations with reasons and risks. Honor named reviewers. Report unavailable models without substitution.
2. Compare answers, verify claims and explain disagreements. Recommend a next step. Only make authorized fixes after all replies.
3. Default to high effort, two rounds max (design one, security or major architecture five at xhigh). For undecided designs, offer three mockups first. Honor user overrides.
4. For code or `council N`, request scores /10 (target N, default 9). Stop at consensus with targets met, repeated findings or cap. Never assume approval.
5. Report models, scores by round, blockers and stop reason in the PR description or final reply.
