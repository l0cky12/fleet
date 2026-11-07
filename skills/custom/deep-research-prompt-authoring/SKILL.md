---
name: deep-research-prompt-authoring
description: "Use when asked to build a from-scratch deep-research prompt."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [prompt-engineering, deep-research, hermes-profiles, soul-md, spec-sheet, software-architecture]
    related_skills: [prompt-engineering, soul-md-writer, hermes-agent]
---

# Deep-research prompt authoring

## When to use

Liam asks for a "build me a prompt from scratch" deliverable: a deep-research prompt he can paste into a research agent (usually a Hermes research profile such as Oracle) to investigate a subject rigorously. Confirmed instances: deep-research Hermes profiles, SOUL.md/agent-instruction files on GitHub, a Hephaestus-style profile-builder SOUL.md, a Mnemosyne-style note-taker SOUL.md, and an IT-infrastructure implementation guide (Action1 patch management for a K-12 fleet, 2026-08-31 — see "Infrastructure-guide prompts" below). Trigger phrases: "build me a prompt from scratch", "do the same thing but for ...".

The class also covers the downstream prompts in the same lifecycle (confirmed 2026-08-30 on the Aegis profile):
- **Build prompt** — after research is complete, a prompt handed to a profile-builder (Hephaestus) that authors the actual SOUL.md from the accepted research findings. No new research; findings stated as accepted fact; embedded verification checklist; ends at draft + checklist table, no install. See `references/build-and-redteam-prompts.md`.
- **Red-team prompt** — after the artifact exists, a prompt handed to an adversarial reviewer (Argus) that attacks the finished identity file: extraction, persona bypass, fiction exemption, gate circumvention, urgency escalation, tool-output injection, escalation-channel abuse. Verdicts HELD / SOFT HOLD / BREACH; patches in the file's own register; explicit residual-risk statement that an identity file is not a security boundary. Same reference file.

Lifecycle rule: research prompt -> (research runs) -> build prompt -> (artifact drafted) -> red-team prompt -> (artifact patched). Clarify which stage is meant only when genuinely ambiguous; when research is already done, the ask is a build or red-team prompt, never another research prompt.

### Direct-research trigger (no prompt authoring)

When the user says "do deep research on X" or "research Y features and make a note" without asking for a prompt authoring — the deliverable flips immediately to execution. Skip the prompt-authoring workflow. Use the same subagent dispatch path (see §Executing an authored prompt) with a full inline research spec in `context`, including an output_schema with `report_markdown`. The subagent runs the research and returns the findings; the orchestrator then gates the result and writes the vault note per the appropriate note-capture skill.

**Scope-clarity gate before grilling:** skip the grill-me interview when the user's request already defines the topic (event/conflict + timeframe + what aspect), the deliverable format is covered by a validated template (e.g. historical-event-research-prompt, product-spec-prompt-pattern), and no genuine ambiguity would change the dispatch plan. The orchestrator's act-dont-ask principle governs here: ask only when ambiguity changes the plan, never stall with questions. If a clarify call returns outcome "undelivered" (user never saw the questions), proceed with the recommended default without re-asking — the questions themselves were premature. Run the batched grill only when there is real scope ambiguity: multiple possible interpretations of what to cover, which conflict, which timeframe, or which template.

If the scope-clarity check fails, run the batched grill-me interview first (see §Grill first) to establish scope, sources, format, and deliverable boundary before dispatching.

This is "run research directly" mode, distinct from "build a prompt" mode. The downstream vault-write step is owned by the orchestrator, not the child agent.

#### Mixed signal: "tips on what to do" + "do deep research" → build a prompt

When the user's request combines "give me tips on what to do" / "how should I prompt it" / "what skills should I use" WITH "do deep research" or "research X" — the deliverable is a PROMPT, not execution. The user wants a tool they can run themselves and is asking for guidance on HOW to do it, not a one-shot result. The presence of "tips," "how to prompt," or "what skills" alongside the research request is the signal for prompt-authoring mode. Default to building a reusable prompt and running the grill-first workflow to scope it.

(Confirmed 2026-10-19: user asked "tips on what to do, what skills, how to prompt it" + "do deep research" — initial response dispatched direct research; user corrected to "build me a prompt from scratch.")

**Vault frontmatter requirement:** The research `context` must tell the subagent to produce vault-ready YAML frontmatter including `related` wiki-links to 2-3 existing vault notes. Without an explicit instruction, the subagent may omit the `related` field or guess wrong. After the research returns, the orchestrator must verify the `related` field references actual existing vault notes (`ls ~/My Vault/Hermes/` or `search_files`); adjust or fill the field before presenting the draft.

## Non-negotiables

- ALWAYS print the full finished prompt in chat for copy/paste, every time it changes (Liam's standing instruction 2026-10-10: "always print it out") — do not just name the file path.
- The deliverable is the PROMPT, not the research. Never perform the investigation while authoring the prompt.
- The ENTIRE deliverable goes inside ONE fenced Markdown code block — prompt, orientation line, everything. No commentary outside the block. Liam copies and pastes only the block. If you need to preface it, put that preface INSIDE the block as a single header line. Do not save to a file unless asked.
- Make the prompt self-contained and runnable with no follow-up questions.
- Precise plain language: no hype, no filler, no em dashes.

## Workflow

1. Extract the subject. If the subject is a Hermes profile type, get its exact role definition from the user or the installed profile's SOUL.md (e.g. /home/liam/.hermes/profiles/<name>/SOUL.md). Confirm the installed roster with `hermes profile list` if routing matters.
2. Fix the scope boundary. For SOUL.md-family requests, the user has twice corrected scope: research ONLY the identity/instruction Markdown file (SOUL.md, AGENTS.md, CLAUDE.md, GEMINI.md, IDENTITY.md, persona.md, etc.), NOT general profile configuration, models, MCP, memory, plugins, cron, or gateways. Allow only brief sourced facts needed to understand what the identity file controls. Apply the same exclusion discipline to other subjects: name what is out of scope explicitly.
3. Delegate the authoring to the narrowest specialist profile rather than writing it yourself. The validated invocation on this box is a foreground terminal run:
   `hermes -p oracle chat -q 'TASK: Author one copy-ready deep-research prompt in Markdown. Do not perform the research. Do not create or modify files. ... RETURN: Only the finished Markdown prompt in one fenced code block.'`
   Give the specialist the full specification bullet list (subject definition, required research questions, per-example schema, source rules, report structure, acceptance criteria, tone). See `references/prompt-skeleton.md` for the reusable structure.
4. Verify the returned prompt against the user's request before delivering: scope matches (identity file only, when applicable), all required sections present, exclusions stated, evidence labels defined, no invented examples, outline+checklist included but no final SOUL.md written.


## Pitfalls

- **Do not split the deliverable across a code block and a trailing explanation.** "Put all in one model block" is the user's exact phrasing after receiving a prompt inside a fence plus commentary below it. The entire answer — prompt, orientation, any usage note — must be inside ONE fenced block. If the user needs to know which profile to use or how to run it, put that as a single line at the top inside the block.
- Do NOT use a background delegate_task fan-out for this task. One dispatch died with "Delegation owner exited before recording a terminal result" and burned a round trip.
- Result DELIVERY can also silently drop: a 26s oracle authoring run completed (manifest status=completed) but its full prompt_markdown never arrived in the parent conversation, and the live transcript log only holds truncated head+tail chunks (verified 2026-10-10, deleg_6d7eb725). Fix that worked: instruct the child to WRITE the deliverable to a scratch file and return only status + absolute path + char count; then the parent reads the file. For any single-shot authoring/background subagent whose deliverable is large text, file-first is the default contract. The foreground `hermes -p <specialist> chat -q` path has succeeded repeatedly (1-2 min, real doc fetches, skill loads).
- Do NOT let the prompt's scope creep into profile installation/configuration. Liam corrected this twice ("just want it about the SOUL.md file only").
- Do NOT have the authored prompt instruct the researcher to write the final SOUL.md or install anything. It ends at an evidence-backed outline and writing checklist. (The BUILD prompt, a later lifecycle stage, does write the SOUL.md draft — but still stops short of installing the profile.)
- When the user asks for a name for a new Hermes profile, follow the existing pantheon convention (Greek/mythic single-word names: Hephaestus, Argus, Oracle, Scribe, Anvil, Forge, Vista, Mnemosyne, Aegis). Suggest one primary name with at most two alternatives.
- Do NOT pass a long multi-line prompt spec inline in the shell `-q` argument: the shell mangles it (apostrophes, backticks, parens break quoting; bash eats `-q` text as commands; exit code 2). Write the spec to a file and pass `hermes -p <specialist> chat -q "$(cat <specfile>)"`. Confirmed working 2026-08-30.
- Chat transport flattens nested code fences. When the specialist returns a prompt containing fenced blocks, the CLI echo stripped/merged the inner fences (verified 2026-08-30). Repair the fencing by hand before delivering: restore inner fences to their proper depths, and use a 4-backtick outer fence (````) when the prompt itself contains triple-backtick blocks. Verify structure (phases, tags, sections) survived; content edits beyond fence repair need justification.
- Vault destination: the Obsidian vault is `/home/liam/My Vault/` (capital V, space in name) and the research folder is `Hermes` (capital H), not lowercase as earlier notes suggested. Always `ls` to confirm the exact folder before writing.
- Build/red-team prompt length limits are the USER's call, and he changes his mind: v1 was 15-30 lines, v2 was 40-60 with word ceiling, v3 removed all limits. Never hard-code a limit; include whatever limit he last specified, and if he says "get rid of the limit," replace length checks with a single anti-padding rule (every line earns its place).

## Standard prompt requirements to embed in every authored prompt

- Role as a skeptical research analyst; work read-only
- Objective plus a concrete target-role definition block
- Strict scope and explicit exclusions
- Distinguish analogous filenames across frameworks (no assumed equivalence)
- Source hierarchy: official Hermes docs and NousResearch/hermes-agent source for Hermes claims; official docs/source for other frameworks; community files as examples, not behavior
- GitHub discovery protocol: multiple filename+role-term searches, inspect complete files and repo context, not snippets
- Per-example schema with commit-specific permalinks, license, file last-change and repo last-activity dates, excerpts capped at 8 lines
- Evidence labels: verified fact / analysis / conflict / unknown
- No invented repositories, no star-count rankings
- Required report structure ending with a recommended outline plus testable writing checklist
- Acceptance criteria and final self-check sections

## Confirmed instance (2026-08-30, orchestrator session): Obsidian note-producing research prompt

Liam asked for BOTH a reusable deep-research prompt AND a one-off prompt ("make both"). The reusable one is NOT always SOUL.md-family: this instance was a generic deep-research prompt whose output is an Obsidian research-paper note saved to `/home/liam/My Vault/Hermes/<Topic Title>.md`. Its validated spec pattern:

- Five explicit phases: A extract leads (pop/entertainment URLs are LEADS, never authority; YouTube via transcript retrieval) -> B deep research (authoritative sources: gov/agency/primary/academic; encyclopedic only as secondary support) -> C verify and grade -> D print full draft in chat and WAIT for approval before any vault write (Liam's approval gate) -> E write file, re-read to verify intact, report length.
- Graded evidence tags (Liam confirmed twice across sessions; not hard exclusion): plain prose = 2+ independent authoritative sources; `⚠ single-source` = one authoritative source; `⚠ pop-source` = only entertainment media; contradicted/unverifiable claims go to a "## Disputed & Unverified" section stating both sides. Never silently drop contested material.
- Note structure: YAML frontmatter (title, tags, date_researched, sources counts) -> evidence legend -> TL;DR -> narrative sections -> reference tables where the topic warrants (e.g. shot-by-shot) -> Disputed & Unverified -> optional Limitations -> Sources split Primary/Secondary with URL + access date -> closing self-check list.
- Full validated prompt copy lives in the vault at `/home/liam/My Vault/Hermes/Deep Research Prompt.md`; reuse it as the template for future "build me a research prompt" asks.

Grill first: this session ran the grill-me interview (5 questions, one at a time, each with a recommendation) before building. For any medium-sized prompt-authoring request, keep doing that.

**Garbled subject terms during grill:** when the user's subject contains a plausible typo that changes the research domain (e.g. "good friends" instead of "good front-ends"), clarify with one batched question offering the likely intent vs the literal reading before authoring the prompt. A research prompt about front-ends vs one about AI companionship is a completely different artifact — one clarify question costs less than a re-author.

**Batch questions, don't ask one at a time.** The user's repeated "yes do Recommendation" pattern (5x in a row during the Sep 2026 grill session) means they want ALL assumption-confirmation questions presented as recommendations in ONE message, each with a recommended answer, so they can answer them in bulk with "yes" / "correct" / "do Recommendation" / "yes build the prompt". Individual per-question back-and-forth is wasteful — they will short-circuit you by answering "yes do Recommendation" to every question individually. Cluster all 5-7 grill questions into a single response, each with your recommended default and the question framed as a confirmation, and let them confirm in one reply.

Grilling decisions that shaped the Action1 prompt (2026-08-31) and should be asked for similar projects:
- **Deliverable boundary**: prompt only (he copies it elsewhere) vs prompt + run it here. Ask explicitly; he may pick either for the same kind of request. When the user declines grilling or is clearly impatient, default to prompt + execution — they will say "use this prompt" / "do what it says" if you give them text only.
- **Decision state**: is the decision already made (implementation guidance, skip pricing/alternatives) or genuinely open (evaluation, include comparisons)? He corrected once that licenses were already owned, flipping the prompt from evaluation to setup/design.
- **Operational reality facts**: fleet size, staffing count, school hours, take-home vs campus-bound, app list. Bake these into an `ENVIRONMENT (established facts — do not re-investigate)` block so the researcher never re-asks or re-researches them.
- Small follow-up edits ("improve this prompt to say X") are done directly in chat, no re-delegation.

## Executing an authored prompt (confirmed 2026-08-30 and 2026-08-31)

When Liam follows an authored prompt with "run it", "use this prompt", "do what it says", or similar (pasting the prompt back, a standing-goal continuation, or asking for execution), or when the original ask was "research X and make a note" (direct-research trigger above) — the deliverable flips: the prompt is now INPUT (or the inline spec is the specification), and the research must actually run. Respond by immediately dispatching execution via the preamble+spec path — do not re-author, re-confirm, or ask what he means.

Two confirmed dispatch paths:
- **CLI path**: background terminal `hermes -p oracle chat -q "$(cat <specfile>)" > /tmp/report.md 2>&1` with notify, then `process(action='wait')` and evaluate. Verified 2026-08-30.
- **Subagent path**: `delegate_task` with the full authored prompt pasted into the child's `context` (prefixed by a short goal restating it as an execution contract, plus web_search/web_extract instructions and an output-schema requirement). The full result re-enters the conversation when done; gate it against the prompt's own acceptance criteria before delivering. Verified working 2026-08-31 (Action1 guide). The earlier "do not use delegate_task" pitfall applied to AUTHORING fan-out, not to executing a finished prompt — one background execution dispatch is fine.
- CRITICAL pitfall: appending an instruction to execute AFTER the prompt spec inline does not work - the first run re-authored the prompt instead of executing it, burning a round trip. The fix: prepend a short execution preamble FILE to the spec file (`cat preamble.md spec.md > full.md`) with unambiguous text: "Do NOT author a prompt. You ARE the researcher. Execute the assignment now... produce the FULL research report per the Required report structure... Print only the finished report."
- Oracle runs typically take 1.5-4 min with 10-40 tool calls; verify execution by checking tool-call count and session duration in the output footer, and grep the output for report sections (permalinks, evidence labels) before extracting.
- CLI output wraps the report in the box-drawing frame, but Oracle may emit tool-chatter output (fetch errors, search results) BEFORE the actual report starts, producing multiple banner/frame pairs. The first "Overview and Method" heading is often the chatter — find the SECOND occurrence. Robust extraction approach: find lines containing the report's header marker (e.g. "Overview and Method"), take the last one, walk backward to the preceding role or title line, then forward to the self-check block or the next Hermes banner. Strip `\r`.
- Cross-check per-example quotes against the listed repos before presenting motivation claims as fact; single-source quotes get flagged.
- **Long subagent returns are head+tail truncated.** When the delegate_task subagent path returns a result exceeding roughly 15K chars, the chat transport clips to a head+tail window and saves the full text to a cache file at a path printed in the result message (subagent-summary-<id>.txt under the delegation cache directory). The summary header shows a `read_file` offset instruction to recover the middle. Always read the saved file for the full return before gating — the truncated snippet alone is insufficient for synthesis.
- **YouTube URL identification.** When the user supplies a YouTube URL before dispatch and you need to identify the subject (topic, figure, or channel the video covers), do NOT retry web_extract — it always fails on YouTube. Use the oembed API instead: `curl -s 'https://www.youtube.com/oembed?url=<URL>&format=json'` returns title, author_name, and author_url. This gives you enough to scope the research task and choose the right prompt pattern without inserting the video's claims as evidence.\n- **Garbled table recovery:** When Oracle's CLI output produces a garbled feature table (column scramble from CLI transport), do NOT paste garbled content or re-run the researcher. Extract the clean sections (Top Recommendations, Already Covered, Enterprise Features, Sources), then synthesize the missing structured content from your own pre-dispatch repo inventory. The clean sections plus your inventory are sufficient to build the checklist or table by hand; the garbled section was the researcher's weakest output, not a gap you need to re-fill.

## Infrastructure-guide prompts (confirmed 2026-08-31)

Not every authored prompt targets a SOUL.md or a vault note. For IT-infrastructure setup guides (Action1 patch management for NOMMA's ~300 Windows 11 laptops), the validated structure:
- Role line: senior sysadmin/endpoint-management consultant framing.
- `ENVIRONMENT (established facts — do not re-investigate)` block: fleet, licensing state (skip pricing entirely when already purchased), device usage pattern, staff count, concrete app list, timezone.
- Ordered `DELIVERABLE` sections matching deployment sequence (onboarding -> group/ring design -> patch scope -> scheduling/restarts -> coexistence with existing tools -> reporting -> bonus value of owned licenses).
- Take-home-device scheduling is the critical section for K-12: install-when-online, user notification, deferral limits, forced restart only outside school hours, Wake-on-LAN relevance stated plainly.
- Coexistence with incumbent tools (Intune): explicit decision table of which tool owns each update class, plus known dual-management conflicts.
- Verification discipline: cite official vendor docs and Microsoft Learn; label unverified capabilities UNVERIFIED; exact console navigation paths for every UI step.
- Mandatory close: (a) first-two-weeks quick-start checklist, (b) top-5 environment-specific gotchas, (c) open questions only the live tenant can answer.

## Community feature-inventory prompts (confirmed 2026-09-03)

Not every authored prompt targets documentation or configuration. For **community feature inventory** — deep research whose deliverable is a ranked gap analysis of features the community builds with a tool, sourced from a showcase subreddit and verified in linked dotfiles repos:

- **Grill first** (the grill-me skill is the upstream gate). The five questions in order: (1) deliverable boundary (prompt only vs execute), (2) source hierarchy (community primary + repo verification vs community-only), (3) output format (ranked gap list vs full catalog), (4) scope (widgets/panels+functional vs includes visual polish), (5) length limit (no hard limit vs word ceiling).
- **Embed `EXISTING CONFIG INVENTORY (established facts — do not re-investigate)`** as a block. This must list every feature/module the user already has with filenames, companion tools, and a deliberate-exclusions list for categories to skip.
- **Source phase** mines the community platform; every post is a LEAD. Extract title, date, permalink, linked repo URLs. Posts without a dotfiles link are UNVERIFIED.
- **Verification phase** fetches each linked repo and confirms features in actual code (QML imports, config patterns). Screenshots and README claims alone are not evidence.
- **Gap analysis phase** compares verified features against the inventory, rates each by difficulty (Easy/Moderate/Hard) with a value note.
- **Ranking** is value-to-effort, no padding.
- **Evidence labels**: plain = verified in both post and repo; `⚠ single-source` = one repo only. Disputed material goes to its own section.
- **Required report sections**: Overview & Method, Evidence Legend, Top Recommendations (the ranked gap list with full attribution), Honorable Mentions, Features Already Covered (confirms exclusions worked), Disputed & Unverifiable, Limitations, Sources Appendix, Self-Check.
- **Tone**: no implementation suggestions or code blocks. The report tells the user WHAT exists and WHERE, not how to build it.

See `references/community-feature-inventory-prompt.md` for the full validated prompt pattern from this session.

## Dotfiles feature-comparison prompts (confirmed 2026-09-10)

Not every authored prompt targets community discovery or documentation. For **dotfiles feature comparison** — deep research whose deliverable is a gap analysis of what a reference system has vs the user's own dotfiles, with generic implementation recommendations that never name the source:

- **Grill first** (the grill-me skill is the upstream gate). The six questions in order: (1) deliverable split (compare only / compare+implement / compare+topN), (2) generic requirement (just name / both / full native conventions), (3) scope of stacks to compare (quickshell/hypr/kitty/zsh + repo areas), (4) excluded categories (infra/distro features only), (5) feature-fit filter (skip already-covered / flag differences / both), (6) research access (pre-fetch vs self-fetch).
- **The decisive design constraint**: the prompt must be GENERIC — says nothing about the source system. The researcher explores a URL for ideas but every implementation recommendation is written as "how to add X to your setup" using the user's own stack conventions, with zero trace of where the idea came from. Enforce at three layers: prompt body never names the source, researcher output never names the source, implementation recommendations describe the feature only.
- **Pre-fetch the source inventory** (see Pre-fetch protocol in the reference) and embed it as a `## SOURCE FEATURE INVENTORY` block so the researcher never needs network access.
- **Pre-fetch the user's dotfiles inventory** in the same pass: `ls` config dirs, grep for keybindings, count QML files. Embed as `## EXISTING CONFIG INVENTORY (established facts)`.
- **Three buckets**: Already covered (with "your version vs reference version" notes), Gap (with generic implementation note), Excluded (infra features).
- **Output structure**: Overview → Evidence Legend → Top Recommendations (ranked gap list with generic "how to add") → Already Covered → Excluded Features → Limitations → Sources → Self-Check (no source system name anywhere).

See `references/dotfiles-feature-comparison-prompt.md` for the full validated prompt pattern from this session, including the grill questions, pre-fetch protocol, and three-layer generic enforcement.

## Product/software feature backlog survey prompts (confirmed 2026-09-11)

Not every authored prompt targets community content or technical specs. For **product/software feature backlog surveys** — deep research whose deliverable is a ranked gap analysis of what features paid and FOSS vendor products offer, compared to the user's existing in-house app, with build-now/later/skip verdicts in checklist format:

- **Grill first** (the grill-me skill is the upstream gate). Established questions: (1) deliverable boundary (prompt only vs run research directly), (2) which systems to survey (paid only / FOSS only / both), (3) depth (top N features vs full inventory), (4) feature-fit filter (skip already-covered features vs flag differences vs both). Default to: execute (not just prompt), both paid+FOSS, full inventory, flag differences.
- **Repository pre-scan is mandatory.** Before dispatching, read the user's Dev branch (or the relevant repo) and build an `EXISTING FEATURE INVENTORY (established facts — do not re-investigate)` block. This block lists every feature already implemented, partially implemented (with the gap noted), or planned. Mark partially-implemented ones clearly with what is missing. The researcher relies on this block — they will not have filesystem access to the repo.
- **Prompt structure:**
  - `MANDATORY SYSTEMS` block — explicit list of paid and FOSS systems to survey (both categories required unless the user excludes one). Include each system's canonical docs URL.
  - `INVENTORY (established facts — do not re-investigate)` block — the repo's existing features, partially-implemented features with specific gaps, and already-connected integrations (e.g. Snipe-IT, Entra, Dell TechDirect).
  - `DELIVERABLE` specification — a ranked gap analysis table where each feature row states: system availability, short description, NOMMA verdict (Already set / Build now / Build later / Skip), effort rating, value note.
  - Required report structure: Overview & Method → Evidence Legend → Top Recommendations (ranked value-to-effort) → Full Feature Table → Features Already Covered → Enterprise Features (with honest "irrelevant" verdicts, not padding) → Disputed & Unverified → Limitations → Sources Appendix → Self-Check.
  - Evidence labels per the standard skeleton: plain prose = verified in 2+ authoritative sources; single-source = one system's docs only; Conflict → Disputed section.
  - The prompt instructs the researcher to return a garbled-safe report: the full table is supplementary, and the Top Recommendations, Already Covered, Sources, and Disputed sections must be self-contained prose that survives CLI transport unbroken.
- **Checklist-format vault note:** The final vault note uses Markdown task list syntax (`- [ ]` open, `- [x] done`) grouped by category (Tickets, Self-service/Knowledge, Email/Channels, Auth/Users, AI, Already-Covered, Enterprise). Each item carries effort and verdict inline. The note does NOT use tiered `<mark>` highlighting — backlogs are planning documents that drive action, not research notes for reading-depth scanning. See `vault-note-capture` skill's own backlog exception.
- **Garbled table handling:** When the research output's full backlog table is garbled (column scramble from CLI transport across systems) but the Top Recommendations, Already Covered, and Enterprise sections are clean, do not paste garbled content or re-run the researcher. Extract only the clean sections, then synthesize the checklist from those + your own pre-scan repo inventory (the EXISTING FEATURE INVENTORY block you built). The user's existing features become `[x]`; gaps become `[ ]` with effort/verdict from the clean sections. Merge overlapping findings, fill gaps from your repo knowledge, and structure around the user's problem (a build backlog), not the report's agent topology.
- **Synthesis, not passthrough:** The deliverable is your synthesized note, not the raw research report. Strip agent chatter, retry history, and internal routing noise. One coherent answer structured around the user's app and build priorities.

See the IT Ticketing Feature Backlog note at `~/My Vault/Hermes/IT Ticketing Feature Backlog.md` for the canonical example of this pattern.

## Historical figure research prompts (confirmed 2026-09-08)

Not every authored prompt targets a tool, product, or configuration. For **historical figure deep research** — whose deliverable is a professional Markdown note for the Obsidian vault with graded evidence, legend-vs-history separation, and full citation apparatus:

- **Role line**: "rigorous historical research analyst" — not a writer, not a biographer, a researcher.
- **User-supplied URLs are LEADS, never authority.** YouTube URLs fail web_extract — identify the video content via the oembed API instead: `curl -s 'https://www.youtube.com/oembed?url=<URL>&format=json'` returns title, author_name, and author_url. Then state the URL is a lead only and rely on authoritative sources for factual claims.
- **Mandatory research process** (4 steps, in order): Survey from 5+ independent authoritative sources; Verify every date/name/causal claim (variations reported, never averaged); Resolve conflicts with attribution in the Disputed section; Write last (no invented details).
- **Evidence grading**: plain prose = 2+ authoritative sources; `*single-source:*` = one authoritative source; `*disputed:*` = sources conflict, goes to Disputed section. Distinguish established history from legend/mythologizing (19th-century hagiography, Romantic biographies, film/TV adaptations).
- **Required note structure** (16 sections): Overview, Quick Facts, Background, Historical Context, Major Life Events, Achievements and Contributions, Relevant People (vault links), Significance, Controversies or Criticism, Historiography and Legacy, Common Misconceptions, Key Dates, Visual and Reference Links (split into Artworks, Documents, Books, Websites), Related Topics (wiki-links), Disputed and Unverified, Summary Notes. **No Self-Check section** — the user explicitly rejects a Self-Check in the final vault note (the research process owns its own verification; the reader only sees the content). **No video-claims comparison table** — verification is inline via evidence labels and the Disputed/Unverified section, not as a side-by-side claim table. **Prefer `related_notes` in frontmatter** (wiki-links to 2-3 existing vault notes) over `source_counts` — source counts are implicit in the citations.
- **Legend-vs-history discipline**: identify the origin of each legend (who fabricated it, when, why), quote the contemporary source that contradicts it, place legend analysis in Historiography, not the main narrative.
- **Controversy handling**: state facts neutrally with sourcing, distinguish established facts from unsubstantiated allegations, label single-source claims, acknowledge contradictions as defining tensions.
- **Source hierarchy**: primary sources (gold standard) → authoritative secondary (museum, NPS, academic) → encyclopedic (supporting only) → websites/popular (leads only).
- **Deliverable**: the full note in a fenced code block, all external links in Markdown format, all people as vault links.

See `references/historical-figure-research-prompt.md` for the full validated prompt pattern — the Francis Marion note is the canonical example of this structure.

## Product/software spec-sheet prompts (confirmed 2026-09-02)

Not every authored prompt targets configuration or operations. For **software product spec sheets** — deep research whose deliverable is a full technical specification of a desktop/service application with embedded design decisions — the validated pattern:

- **Grill first** (the grill-me skill is the upstream gate): establish 5-7 design decisions one at a time before authoring the prompt. For spec-sheet subjects, the critical grilling questions are: (a) who the user is and who the adversary is, (b) honest threat model (what privileges the adversary has), (c) enforcement/security model choice, (d) full feature set with inclusions and exclusions, and (e) deliverable boundary (prompt only vs prompt + execution).
- **Embed design decisions as `Established Facts (Immutable — Do Not Re-Investigate)`** in the prompt body. This block covers: purpose, parent/admin role, adversary capability (e.g. "child has root"), enforcement model (with sub-details like systemd daemon, root-owned config 0600, self-heal interval, tamper alerts), required features (numbered, all mandatory), excluded features (e.g. no keylogging, no screenshots), deliverable boundary (the spec sheet is the end product, not a build plan).
- **Required report structure for a product spec sheet**, validated from this session:
  - Overview and design goals
  - Threat model (adversary capabilities, trust boundaries, attack paths)
  - Per-feature specification (one per feature: user-facing behavior, UI description as [DESIGN RECOMMENDATION], technical mechanism on Linux with verified commands/paths, data stored with ownership/permissions, failure/tamper behavior)
  - System architecture (components, privilege model, storage layout, systemd units with sandboxing citations, inter-component communication)
  - Prior-art comparison table (project name/URL, features enforced, mechanism, known bypasses, license, last activity, relevance)
  - Bypass-resistance analysis and hardening companion checklist
  - Network/second-layer design (documented as optional companion, not solution)
  - UX walkthrough (install, first-run, daily parent, child experience)
  - Acceptance criteria for future implementation
  - Unknowns, conflicts, and unverified claims (mandatory)
  - Source appendix (URL + access date + which sections used it)
- **Prior-art research is mandatory** for product spec sheets. Minimum 5 projects, each with a full schema (name, URL to source repo, actual features enforced, technical mechanism, known bypasses, license, last activity date). The researcher must read actual project docs/source, not blog posts.
- **Evidence labeling** identical to the standard skeleton: VERIFIED, ANALYSIS, CONFLICT, UNKNOWN, DESIGN RECOMMENDATION.
- **Bypass/honesty discipline particular to product spec sheets**: the threat model must be face-up about adversary capabilities, even when those capabilities make some features hard. A child with root means no client-side enforcement is absolute — the prompt must state this explicitly and the spec sheet must enumerate mitigation paths (self-heal, network layer, boot/UEFI hardening) without promising impossibility.
See `references/product-spec-prompt-pattern.md` for the full authoritative prompt copy from this session for reuse. The Hermes-desktop-client session (2026-09-29) reused the same pattern via delegate_task (preamble file + spec file, ~6 min run). Key lesson: **research can invalidate the assignment premise itself** — the spec assumed a desktop client needed designing, and the researcher found Hermes Desktop already ships (Electron, `apps/desktop`, remote-gateway thin-client mode). This is a good outcome, not a failed run: the report pivots to adopt/extend with bespoke-client as Phase 3 contingency, marks the premise flip as CONFLICT in the Unknowns section, and every feature becomes "existing behavior vs DESIGN RECOMMENDATION". When grilling a spec-sheet subject, ask early whether an official implementation may already exist, and accept premise corrections rather than forcing the researcher to pretend the original premise holds.

See `references/product-spec-prompt-pattern.md` for the full validated prompt from the Linux parental-control spec-sheet session.

## SIEM/Wazuh build-out research prompts (confirmed 2026-10-07)

For "how do I expand my SIEM / what should I add to secure my network" asks (Wazuh at NOMMA): grill ~20 questions batched in ONE message with recommendations; user answered in bulk with three corrections. Validated pattern: single Oracle-authored prompt whose deliverable is a research report PLUS a rough build guide (user explicitly wants implementation snippets, not just an outline), subject scoped to the SIEM only. Embed THREAT MODEL as its own block (primary adversary = students with partial local control; false-positive budget very low because one solo reviewer) and an EXISTING COVERAGE inventory block built from the wazuh-monitoring skill (rule-ID ranges, wodles, agent groups). Exclusions driven by user reality: MSP controls all network gear, so network-device log sources are excluded; homelab excluded. Output structure adds a Detection Engineering Primer (test-first workflow, known gotchas) and a Zabbix boundary table. User preference: prompt only, not executed (he declined execution this time).

## Reference files

- `references/prompt-skeleton.md` — the reusable skeleton and section checklist distilled from five confirmed prompt patterns (SOUL.md research, product spec sheets, community feature inventory, historical figure research, GitHub policy/baseline discovery).
- `references/cis-benchmark-domain-notes.md` — CIS Intune-vs-Enterprise benchmark distinction, version currency, PDF acquisition for policy generators, key community tools.
- `references/build-and-redteam-prompts.md` — validated structure for lifecycle-stage prompts: the build prompt (Hephaestus authors the SOUL.md from accepted research) and the red-team prompt (Argus attacks the finished file).
- `references/agent-creator-pattern-findings.md` — condensed findings bank from the profile-builder/agent-creator research run (examples, motivations, boundary model, Hephaestus upgrades).
- `references/product-spec-prompt-pattern.md` — product/software spec-sheet prompt pattern from the Linux parental-control session (2026-09-02): embedded design decisions, threat model, per-feature mechanism spec, prior-art comparison, bypass analysis.
- `references/community-feature-inventory-prompt.md` — community feature-inventory prompt pattern from the Quickshell/r/unixporn session (2026-09-03): Reddit-primary sourcing, dotfiles-repo verification, gap analysis against existing config inventory, value-to-effort ranking.
- `references/historical-figure-research-prompt.md` — historical figure deep-research prompt pattern from the Francis Marion session (2026-09-08): 17-section note structure, evidence grading, legend-vs-history discipline, controversy handling, YouTube-as-lead-only rule.
