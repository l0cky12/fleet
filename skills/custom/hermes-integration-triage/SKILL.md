---
name: hermes-integration-triage
description: "Evaluate whether to adopt a new Hermes integration, tool, service, or memory backend. Compares against existing alternatives with token-cost analysis, setup overhead, and fit-for-user-workflow assessment."
version: 1.2.0
author: Hermes Agent
---

# Hermes Integration Triage

- "Should I use X instead of Y?" — where X is a new Hermes integration, memory backend, tool, or service — follow this structured evaluation workflow.

The trigger also covers **deciding whether to flip on a shipped-but-off Hermes feature** (a networked agent-integration like A2A): "how do I enable A2A", "why would I want it", "should I turn on the a2a toolset / gateway platform". Same verdict logic applies — does it cross a real process/machine/framework boundary, is a cheaper native mechanism already in use, and does the new HTTP listener's attack surface justify the gain? See `references/a2a-agent-to-agent-evaluation.md` for the worked A2A example (enablement, security model, localhost-by-default + token-to-widen, SSH-alternative verdict).

## Trigger

Use this skill when the user asks about:
- A new memory backend (Hindsight, mem0, Honcho, etc.)
- A new Hermes integration or plugin
- "Should I use X instead of Y?"
- "What's better, X or Y?"
- "How does X compare to what I already have?"

## Evaluation Workflow

### 1. Research the Tool
- Visit the official docs/site to understand what it actually does
- Focus on concrete capabilities, not marketing language
- Identify: connection modes, auth requirements, dependencies, supported features

### 2. Check the User's Actual Setup
- `hermes memory status` — what memory backends are installed/configured
- `hermes config` — what's currently active
- `hermes sessions stats` — usage volume
- Check the wiki (`wiki-researcher`) for any existing notes about this tool
- Check memory for user preferences

### 3. Compare Against Existing Alternatives
Map the new tool against what the user already has:
- **Built-in memory** — low overhead, always active, ~800 tokens/turn
- **Wiki** — curated knowledge, zero ongoing token cost, on-demand retrieval
- **Other installed backends** — what's available but not configured

### 4. Analyze Token Cost Impact
This is the user's primary concern. Quantify:
- Tool schema overhead per turn (new tools registered in system prompt)
- Auto-recall/auto-inject overhead (tokens injected every turn)
- Auto-retain overhead (API calls, LLM extraction calls)
- Whether the features are used on every turn or only on-demand
- Total: will this add or save tokens per typical session?

### 5. Assess Fit for User's Workflow
- **Structured IT work** (procedures, configs, scripts) → precision matters, wiki is often better
- **Conversational/exploratory work** (research, planning, long discussions) → memory backends add value
- **Token-conscious users** → prefer low-overhead options, on-demand retrieval

### 6. Deliver Recommendation
Structure: what the tool does → how it compares → token math → recommendation → rationale

## Key Dimensions to Evaluate

| Dimension | What to assess |
|-----------|---------------|
| Token cost | Per-turn overhead, on-demand vs always-on |
| Latency impact | Synchronous API calls before/after every turn |
| Precision | Exact recall vs fuzzy semantic search |
| Setup complexity | Auth, deps, config files, daemon management |
| Ongoing cost | API credits, LLM extraction fees, self-hosted infra |
| Privacy | Cloud vs local data storage |
| Durability | Does data survive process restarts? |

## Third-Party Ecosystem Evaluation

When the user asks about adopting a **non-Hermes AI ecosystem** (Claude Code, Codex CLI, gstack, Gemini CLI, OpenClaw, etc.) — tools that run their own agent loop, have their own skill/plugin system, and require their own auth/billing — the evaluation is fundamentally different from a Hermes-native integration comparison.

### Trigger

Extend the trigger to include:
- "Should I use gstack / Claude Code / Codex?"
- "What does this third-party ecosystem do that I don't already have?"
- "Is it worth setting up X alongside Hermes?"

### Evaluation dimensions specific to ecosystem adoption

| Dimension | What to assess | Example (gstack) |
|-----------|---------------|-----------------|
| **Model lock-in** | Does the ecosystem require a specific model provider? | gstack requires Anthropic Claude — user is on DeepSeek/OpenRouter |
| **Billing split** | Will using this mean a second API bill? | gstack = Anthropic API on top of existing OpenRouter spend |
| **Architecture role** | First-class citizen (run directly) or second-class (spawned inside Hermes)? | gstack is a Claude Code extension, would need to be spawned via `claude -p` from Hermes |
| **Feature overlap** | What does the ecosystem offer that Hermes profiles + skills + tools don't already cover? | gstack's `/qa` (browser QA) is a gap; `/cso` (security) overlaps with 817 cybersecurity skills |
| **Workflow relevance** | Does the ecosystem solve problems the user actually has? | gstack's CEO/designer/sprint tools are for product builders — user is K-12 IT admin |
| **Maintenance burden** | Will this require separate updates, config, debugging? | gstack auto-updates but Claude Code CLI needs separate maintenance |
| **Coordination cost** | How much context is lost when spawning vs native? | Spawning Claude Code from Hermes loses session context, requires re-explaining |

### Decision framework

1. **Check model compatibility first** — if the ecosystem is locked to a provider the user doesn't use, that's a hard blocker unless they're willing to pay for a second subscription.
2. **Map every claimed feature to what Hermes already has** — use `hermes skills list --source all`, profile configs, and existing skills. Don't just list features; explicitly call out what's already covered.
3. **Identify the real gaps** — features the ecosystem has that Hermes genuinely doesn't (e.g. real browser QA, multi-agent review pipelines, design mockup generation).
4. **Assess relevance to the user's actual work** — not every cool feature is useful. A K-12 IT admin doesn't need CEO product strategy tools.
5. **Quantify the overhead** — additional CLI install, auth setup, billing management, maintenance, and the friction of crossing ecosystem boundaries.
6. **Recommend or reject** — if the gaps are small and the overhead is high, recommend against. If a genuine gap exists, suggest a Hermes-native alternative (e.g. browser-use plugin vs gstack's `/qa`) rather than a whole ecosystem.

### Example: gstack evaluation

See `references/gstack-ecosystem-evaluation.md` for the full worked example — model mismatch, feature overlap map, gap analysis, and verdict.

### Example: SkillSpector evaluation

See `references/skillspector-evaluation.md` for the full worked example — compatible tool (DeepSeek/OpenRouter), static analysis mode, baseline suppression, and cron setup.

## Verify a claimed Hermes plugin integration is REAL (not hallucinated)

When a plugin repo README says `hermes plugins install <owner/repo> --enable` and claims
hooks/skills/commands, do NOT trust it. Cross-check every surface against the *installed*
Hermes source, read-only, without installing:

- `hermes plugins install --help` — confirm `identifier` accepts `owner/repo` shorthand and
  `--enable` is a real flag.
- `grep -rInE "plugin\.yaml|register_hook|register_skill|register_command|inject_message"`
  against `hermes_cli/plugins.py` in the install dir.
- Confirm the entrypoint is `__init__.py` defining `register(ctx)` (loader does
  `getattr(module, "register")`), that the named hooks the plugin registers (`pre_llm_call`,
  `pre_gateway_dispatch`, etc.) are real hook events, that manifest fields like `provides_hooks`
  exist in `PluginManifest`, and that `register_skill` namespaces skills as `{plugin}:{name}`
  (which is what backs a repo's "registers skills as `ponytail:` " claim).
- A repo that ships a passing integration test importing its own plugin module (e.g. ponytail's
  `tests/hermes-plugin.test.js`) is a strong signal the integration is real and exercised.

If any hook name or `PluginContext` method doesn't exist in the live source, treat the claim as
unverified / likely hallucinated.

## Skeptically read an AI-tool benchmark claim

When a repo claims "X% less code / Y% cheaper / Z% faster / 100% safe":

- Read the raw methodology (`benchmarks/results/*.md` + harness), not the headline. Record scope:
  n, task count, **how many repos**, which model, which engine. n=4 / 12 tasks / 1 repo / 1 model
  is a snapshot, not a law.
- **Do NOT promise cost/token/time savings on a user's reasoning model** (DeepSeek-v4, GPT-5.5)
  when the benchmark ran on Claude/Haiku — a "minimize" ladder can make a reasoning model SPEND
  thinking tokens, inverting cost/time. LOC reduction often transfers (a prompt effect); cost /
  time usually do not (per-model derived). Check whether the README itself discloses this.
- Confirm safety was actually measured (executed adversarial input: path traversal / SQLi / forged
  token / malformed data), and compare against a naive 7-word "prefer one-liners" prompt — a good
  benchmark shows the naive version drops a guard.
- Honesty signals: did they retract/correct earlier inflated numbers after critique, and publish
  their own methodological bug (e.g. a hook firing across all arms)? That's the mark of a
  trustworthy measurement.
- Map wins to the user's workload — big wins often concentrate in one over-build trap the user
  doesn't have (e.g. frontend native-input swaps, irrelevant to PowerShell/K-12 scripts).
- Format verdicts with confidence levels, separate CONFIRMED vs UNVERIFIED, and end with a clear
  adopt / trial / reject.

Full verified point-by-point worked example (ponytail) and the exact commands:
`references/ponytail-coding-behavior-plugin-evaluation.md`.

## External Skill Repo Triage

When the user shares a link to an external GitHub repo that contains a skill (SKILL.md) — or names a skill intended for profile adoption — follow this structured evaluation and installation workflow.

### Trigger

Use this workflow when the user:
- Shares a GitHub repo URL for a skill/tool/agent capability
- Names a skill they want evaluated for adoption into a profile
- Says "we're going to run a skill analysis workflow" or similar
- Asks "what about this one" referring to a skill repo

### Workflow

1. **Clone the repo shallow** — `git clone --depth 1 <URL>` into `/tmp/` for fast inspection. Read the README, SKILL.md, and supporting files to understand what the skill actually does.

2. **Analyze fit** — Answer three questions:
   - **Which profile(s) NEED it?** Key word NEED. A profile that wouldn't use it regularly in core work does not qualify. The orchestrator profile is the user's daily driver — it's the default for general-purpose research and internet-access capabilities.
   - **How specifically does it improve the user's workflow?** Reference the user's actual work: K-12 IT admin managing AD, Intune, Zabbix, PaperCut, Ansible, PowerShell, Windows endpoints, Google Workspace, Dell 1:1, CIS benchmarks, plus broader personal-side projects (home automation, research, writing, learning). A skill that doesn't touch either the work stack OR personal projects is low priority.
   - **Think broadly — work AND personal.** The user explicitly corrected on this point: don't dismiss a skill as "not relevant to K-12 IT admin." Instead, ask two separate questions: (1) "What K-12 IT admin scenario could this serve?" — deepfake detection isn't daily ops, but it IS relevant for incident response (student deepfakes, AI-voice phishing). (2) "What broader personal project could this serve?" — the user uses Hermes for side projects, personal research, and learning too. A skill useful for a side project IS worth installing. Always force yourself to find 2-3 real scenarios from EITHER bucket before concluding "not relevant."

3. **Check for overlap with existing skills** — Before recommending installation, check what skills the target profile already has. Use `hermes --profile <name> skills list --source local` and inspect the most relevant category. Ask:
   - Does the new skill add **new capability**, or does it implement the same capability with a different backend/tool? (e.g., TranscriptAPI YouTube vs yt-dlp YouTube both do the same thing)
   - If overlapping, is the new skill a **clear upgrade** (more reliable, fewer deps, better output)?
   - Can the new skill be installed **alongside** the existing one as a complementary workflow, not a replacement?
   - Report overlap findings explicitly: "This overlaps with [skill X]. The differentiator is [reason]. Verdict: complementary / redundant / upgrade."

4. **Report findings** — Present a clear summary: what the skill does, which profile(s) need it and why, overlap assessment, and how it improves the user's specific workflow. Keep it concise — the user prefers direct, numbered answers without verbose framing. Use a table for comparisons. End with a clear yes/no verdict.

5. **Install on user's direction** — When the user says "setup with [profile name]" or just "setup" (default to the profile you recommended), install the skill:
   - For a SKILL.md: copy into `<profile-home>/skills/<class-name>/` with supporting files
   - For pip tools: create a venv (`python3 -m venv ~/.tool-venv`) — PEP 668 workaround
   - For npm tools: use corepack shims at `/usr/share/nodejs/corepack/shims/`; set `npm config set prefix ~/.npm-global` if no sudo
   - For Agent Reach or similar capability layers: run the tool's install guide
   - Verify after install (file exists, `doctor`, or equivalent check)

6. **Ask "Next skill?"** — Continue the loop until the user says they're done.

### Decision framework

| Factor | Ask |
|--------|-----|
| Capability match | Does the skill solve a problem the profile actually has? |
| Workflow relevance | Does the user do this kind of work regularly? |
| Narrowest profile | Install on the most specific profile, not the broadest |
| Risk | Does the skill need credentials, destructive ops, or internet access? |
| Overlap | Does the user already have a skill covering this? |
| Setup cost | How many dependencies, config steps, and ongoing maintenance? |

### Pitfalls

- **Don't recommend a skill just because it's cool.** The user's workflow is K-12 IT infrastructure — a UI polish skill for frontend devs is not useful here.
- **Don't dismiss a skill too narrowly.** The user uses Hermes for work AND other things. When evaluating, ask: "What K-12 IT admin scenario could this serve?" — not just "does the user do this daily." A deepfake detection skill isn't daily ops, but it IS relevant for incident response (student deepfakes, AI-voice phishing). Always force yourself to find 2-3 real K-12 scenarios before concluding "not relevant."
- **Consider cross-profile skill benefits.** Specialists have their own skill libraries (frontend-engineer has `frontend-development`, etc.). A system like SkillClaw that evolves skills benefits all profiles, not just the one it's installed on. When evaluating, ask: "Does this skill's value chain extend to other profiles?" Don't assume only the install-target profile benefits.
- **Don't force-fit to a profile.** If no profile genuinely needs the skill, say so. "Nice but not relevant" is a valid verdict.
- **Don't skip the "how it helps" analysis.** The user wants to know specifically how their workflow changes, not a generic feature list.
- **Don't install on the orchestrator when a more specific specialist profile exists.** Route to the narrowest match.
- **Don't skip overlap checking.** The user explicitly asked for this. Before recommending, check what skills the target profile already has and report overlap.
- **Don't be verbose in findings.** The user prefers direct, numbered answers with clear verdicts. Use tables for comparisons. No long framing paragraphs.
- **Don't assume npm is on PATH.** On Debian 13+, Node.js is installed but npm is only available via corepack shims at `/usr/share/nodejs/corepack/shims/npm`.
- **Don't use sudo for pip/npm installs.** Use venv and local npm prefix instead.
- **Don't forget to verify after install.** Check the file exists, run `doctor`, or equivalent.
- **Check for broken symlinks** when a profile exists in `ls` output but its directory is a dangling symlink. Report it and suggest fixing it before installing.

## Prompt templates for the user

When the user asks about a tool or service, they may want a **plan-first analysis** — not an installation. Give them a reusable prompt template they can paste back to you. This puts the user in control of the decision.

### Standard prompt template

When the user asks "how would I prompt you to evaluate X," respond with a copy-pasteable prompt block like this:

```
Don't install anything yet. I want you to plan how you would set up [TOOL NAME]
([URL]) in my current Hermes configuration.

Cover:
- Which profile(s) would it belong in and why
- How would it actually work day-to-day
- Would it be a one-off or recurring
- Any conflicts with what I already have
- Whether it's worth setting up at all
```

### Usage pattern

1. User asks about a tool → provide the prompt template above
2. User pastes it back → run the full evaluation (this skill)
3. Deliver a plan with recommendation → user decides go/no-go

### Pitfalls

- **Don't skip the prompt template step.** The user specifically asked for a reusable prompt, not a one-off explanation. Provide the template explicitly so they can copy-paste it.
- **Don't execute during the plan phase.** The user's request is for analysis, not installation. Wait for explicit "go ahead" before running any commands.
- **Don't bury the recommendation.** The plan should end with a clear "worth it" or "not worth it" verdict and a concise rationale.

## MCP Server Setup From a Service URL

When the user says "set up an MCP server for [URL]" (e.g., `https://draw.social-network.work/`), follow this workflow to determine what to configure:

### Workflow

1. **Identify what the URL actually serves.** The site name may have nothing to do with the app behind it — alias/subdomain deployments are common. Curl the page and grep `<title>` and `<meta name="description">` to identify the real app (draw.io, Excalidraw, etc.):
   ```
   curl -sL --max-time 15 <URL> | grep -E '<title>|<meta name="description"|<meta property="og:title"'
   ```

2. **Check whether the URL already serves MCP.** Most web apps don't, but some offer `.well-known/mcp.json` or a `/mcp` endpoint:
   ```
   curl -s --max-time 15 <URL>/.well-known/mcp.json
   curl -s --max-time 15 <URL>/mcp
   ```
   A 404 means no self-hosted MCP — proceed to step 3.

3. **Identify the base application.** The meta tags tell you the app (e.g. Excalidraw, draw.io). If the app is a custom/internal tool with no MCP support, stop and explain: no bridge exists, the closest alternative is [manual export/app-level API workaround].

4. **Search npm for existing MCP server packages** that bridge to that app:
   ```
   curl -s "https://registry.npmjs.org/-/v1/search?text=<appname>%20mcp&size=10" | \
     python3 -c "import json,sys; d=json.load(sys.stdin); [print(o['package']['name'], o['package'].get('version',''), '-', o['package'].get('description','')[:80]) for o in d['objects']]"
   ```

5. **Evaluate the packages.** Prefer higher version, recent publication date, and description matching the user's workflow (CLI-focused for Hermes, browser-extension for interactive tools).

6. **Add to Hermes config.yaml.** Usually as a stdio `npx` server. Mark it `trust: untrusted` if the package is third-party with no reputation — every write-capable tool call will require approval. See `hermes-gateway-operations` for config.yaml editing:
   ```yaml
   mcp_servers:
     <name>:
       command: "npx"
       args: ["-y", "<package-name>"]
       trust: untrusted
   ```

7. **Reload MCP servers.** `/reload-mcp` in chat, or restart the gateway. If Hermes is talking to the user live, verify the server loaded (success message in `/reload-mcp` output, or `hermes mcp status`).

### Pitfalls

- **Don't assume the URL is the app its name implies.** `draw.social-network.work` is Excalidraw, not draw.io. The subdomain is cosmetic. Always read the meta tags to confirm.
- **Don't claim a URL serves MCP without testing both `.well-known/mcp.json` and `/mcp`.** The absence of one doesn't mean the other doesn't exist.
- **Don't point Hermes at a URL that has no MCP endpoint.** There is nothing to connect to — you need a local stdio MCP bridge server. The URL is only the target app that the bridge will write files for / communicate with.
- **Don't just install the first npm package found.** Multiple packages may exist with different approaches (CLI vs browser-extension, file-based vs live-preview). Pick the one that matches how the user uses the app.
- **Don't forget `trust: untrusted` for third-party packages.** A random npm package running on the Hermes host gets stdin access to the Hermes process — treat it as untrusted.
- **web_extract tool may be unavailable** when the web extraction backend is misconfigured or is OpenAI-only (a search backend). Fall back to curl + grep for page structure identification instead of relying on web_extract. The curl+grep approach is faster and more reliable for simple page identification.

## Pitfalls

- **Don't just describe features** — analyze the token, latency, and ecosystem-lock-in impact on their specific workflow
- **Don't recommend without checking their actual setup** — always verify what's installed, configured, and what model provider they use
- **Don't ignore the math** — "will this save tokens or spend more?" is the user's first question
- **Don't assume more features = better** — for structured IT work, simpler and lower-overhead often wins
- **Don't conflate precision vs recall use cases** — a memory backend that's great for conversational recall is not necessarily good for reference documentation
- **Don't overlook ecosystem lock-in** — a Claude Code toolset that requires Anthropic billing is a fundamentally different decision than a Hermes-native plugin that uses the same model provider
- **Don't recommend a whole ecosystem for one feature** — if the user only wants browser QA, don't suggest installing gstack's 30 slash commands; suggest a targeted Hermes plugin instead

## References

- `references/hindsight-memory-backend.md` — Hindsight-specific research findings, token math, and comparison against wiki + built-in memory
- `references/gstack-ecosystem-evaluation.md` — gstack evaluation: model mismatch, feature overlap, gap analysis, and verdict
- `references/skillspector-evaluation.md` — SkillSpector evaluation: model compatibility, static analysis mode, baseline suppression, and cron setup pattern
- `references/skillclaw-setup-pattern.md` — SkillClaw setup on Hermes orchestrator: daemon install, config, OpenRouter API key, Hermes config rewrite, verify, and undo
- `references/ponytail-coding-behavior-plugin-evaluation.md` — how to verify a claimed Hermes plugin/benchmark is real (ponytail worked example): read-only source cross-check recipe + skeptical benchmark-reading method, with reusable red flags
- `references/a2a-agent-to-agent-evaluation.md` — worked A2A enable/disable decision: when it crosses a real boundary, enablement (gateway platform + off-by-default toolset), security model (localhost-by-default, token-to-widen, env vars), and the SSH-<native-alternative> verdict for a single-instance multi-profile homelab