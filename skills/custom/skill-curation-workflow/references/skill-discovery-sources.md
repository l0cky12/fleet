# Skill Discovery Sources

> Curated list of sources for finding Hermes Agent skills, automations, and community content. Researched 2026-07-25.

## YouTube — Creators Who Curate/Test/Round Up Hermes Skills

| Creator | Channel | Type | Notable Videos |
|---------|---------|------|----------------|
| **Dubibubi** | @Dubibubiii (38.8K) | Curated roundups, tutorials | "I Tested 100+ Hermes Agent Automations. These Are The Best"; "Your First Hermes Agent - Complete Setup Tutorial" |
| **Superbash (BoxminingAI)** | Superbash | Skill testing & curation | "Hermes Agent Curator Guide: The AI That Merges Duplicate Skills Automatically" |
| **Parker Prompts** | Parker Prompts | Head-to-head comparisons | "I Tested Hermes Agent vs OpenClaw (My Honest Opinion)" |
| **Happy Shan** | Happy Shan | Release coverage & testing | "Hermes Agent v0.19 Is 80% Faster! Quicksilver Update" |
| **BridgeMind** | BridgeMind | Real-world automation showcases | "I currently have Hermes agents patching bugs automatically" |
| **Hermes Agent Diary** | Hermes Agent Diary | Dedicated Hermes channel | "Stop Trying to Trick AI With Fancy Prompts" |
| **Lama Dev** | Lama Dev | Tutorial + testing | "Finally Found an AI Agent Worth Using | Hermes Agent Full Tutorial" |
| **Leon van Zyl** | Leon van Zyl | Setup-to-24/7 guide | "Hermes Agent: From Setup to 24/7 AI Assistant (Complete Guide)" |
| **Adrian Twarog** | Adrian Twarog | Crash course | "Hermes Agent - Ultimate Crash Course for Beginners" |
| **Tina Huang** | Tina Huang | Fundamentals | "Hermes Agent Fundamentals In 29 Minutes" |
| **AI Foundations** | AI Foundations | Beginner tutorial | "FULL Hermes Agent Tutorial For Beginners in 2026!" |
| **Tonbi's AI Garage** | Tonbi's AI Garage | Quickstart | "Hermes Agent Quickstart: Zero to Working Agent in 10 Minutes" |
| **CodeHead** | CodeHead | Explainers | "Hermes Agent Explained In 5 Minutes" |
| **Cyber Boy** | Cyber Boy | Setup walkthroughs | "You Need to Try Hermes AI Agent (Ultimate Setup)" |
| **OSPY** | OSPY | Mobile/Android | "Hermes Agent on Android Phone" |

## GitHub — Curated Skill Collections & Awesome Lists

| Repo | Stars | Freshness | What It Contains |
|------|-------|-----------|------------------|
| [0xNyk/awesome-hermes-agent](https://github.com/0xNyk/awesome-hermes-agent) | 4,976 ⭐ | Jul 2026 | Independent directory of skills, plugins, memory providers, tools, surfaces, and guides. The #1 community-curated resource. |
| [NousResearch/hermes-agent-self-evolution](https://github.com/NousResearch/hermes-agent-self-evolution) | 4,804 ⭐ | Jun 2026 | Official self-improvement framework — optimizes skills/prompts/code using DSPy + GEPA. |
| [ZeroPointRepo/awesome-hermes-skills](https://github.com/ZeroPointRepo/awesome-hermes-skills) | 335 ⭐ | Jul 2026 | Curated, install-ready skills — 72 built-in + 101 optional + 85 community. Cross-compatible with Claude Code, OpenClaw, Cursor. |
| [aliaihub/awesome-hermes-usecases](https://github.com/aliaihub/awesome-hermes-usecases) | 158 ⭐ | Jul 2026 | Curated real-world use cases backed by primary sources. |
| [ChuckSRQ/awesome-hermes-skills](https://github.com/ChuckSRQ/awesome-hermes-skills) | 72 ⭐ | Active | Production-ready skills — brainstorming, PRD workflows, debugging, Apple integrations, MLOps, document processing. |
| [magnus919/agent-skills](https://github.com/magnus919/agent-skills) | 18 ⭐ | Active | Cross-agent framework skills (Hermes + others). |
| [moonlight-lupin/agent-skills](https://github.com/moonlight-lupin/agent-skills) | 14 ⭐ | Active | Self-contained tested skills for research, creative, productivity, devops. |
| [Moshe-ship/hurmoz](https://github.com/Moshe-ship/hurmoz) | 12 ⭐ | Active | 63 Arabic AI skills — first large non-English collection. |
| [1234567mm/hermes-howto](https://github.com/1234567mm/hermes-howto) | 8 ⭐ | Active | Step-by-step guide and best practices for mastering Hermes Agent. |

## Communities

| Source | URL | Notes |
|--------|-----|-------|
| **Discord (main)** | discord.gg/NousResearch | Primary Hermes Agent community hub — real-time skill sharing, testing, discussion |
| **Discord (secondary)** | discord.gg/jqVphNsB4H | Related community server |
| **Hacker News** | https://news.ycombinator.com/ | Search "hermes agent" — ~15+ active threads. Notable: "Hermes Agent – Open-source AI agent with persistent memory" (↑52), "Tooling Up Hermes Agent" (↑9) |
| **Reddit** | r/LocalLLaMA, r/AIagents | Sporadic Hermes Agent discussion; no dedicated subreddit found |
| **Nous Research GitHub** | github.com/NousResearch/hermes-agent (220K ⭐) | README links to Discord, community chat |

## Notes

- No dedicated Hermes Agent newsletter found on Substack, Beehiiv, or similar platforms.
- Medium/Dev.to blog content exists but is sporadic with no consistent curators.
- This list was produced by a multi-channel search (YouTube API, GitHub API, Reddit, Hacker News, web search) — a reusable approach documented in the parent skill.

## Reusable Research Prompt Template

Feed this to `deep-researcher` or use directly when the user asks to find Hermes Agent skill sources:

```
You are a research agent. Find sources — YouTube channels, GitHub repos, blogs, communities, and newsletters — for Hermes Agent skills and automations.

Search categories:
1. YouTube: "Hermes Agent skills", "Hermes Agent automations", "Hermes Agent tutorial", "best Hermes Agent skills"
2. GitHub: "awesome-hermes-agent", "awesome-hermes-skills", "hermes-agent skills", topic:hermes-agent
3. Communities: Discord (discord.gg/NousResearch), Hacker News, Reddit (r/LocalLLaMA, r/AIagents)
4. Blogs: Medium, Dev.to, Substack for Hermes Agent walkthroughs

Output format per source:
- Type (YouTube / GitHub / Blog / Community)
- Name / Title
- URL
- Why it's relevant (what kind of Hermes skill content)
- Quality signal (stars, subs, engagement)

Only include sources updated within the last 6 months.
```