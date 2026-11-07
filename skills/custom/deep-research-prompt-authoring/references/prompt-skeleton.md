# Reusable deep-research prompt skeleton

Distilled from four confirmed prompts authored for Liam (deep-research profile, SOUL.md identity files, Hephaestus profile-builder SOUL.md, Mnemosyne note-taker SOUL.md). Fill each bracket; keep the order.

## Frontmatter wrapper for the delegation call

Delegate authoring to the narrowest specialist profile. Validated foreground invocation:

```
hermes -p oracle chat -q 'TASK: Author one copy-ready deep-research prompt in Markdown.
Do not perform the research. Do not create or modify files.

The subject is ONLY [SUBJECT + one-paragraph role definition].

The research prompt must instruct a deep researcher to:
- [bullet list of required investigations, source rules, per-example schema fields,
   analysis requirements, exclusions, tone]

Include: role, objective, intended reader, strict scope, exclusions, research
questions, source rules, GitHub search protocol, per-example schema,
cross-example analysis requirements, required report structure, acceptance
criteria, and final self-check. Precise plain language, no hype, no em dashes,
no filler.

RETURN: Only the finished Markdown prompt in one fenced code block.'
```

## Skeleton of the finished prompt (what the specialist must produce)

1. **Title.** "Deep research assignment: [subject]".
2. **Role.** Skeptical technical research analyst; work read-only; never invent repositories, filenames, framework behavior, quotations, commands, or examples.
3. **Objective.** What the report will guide (e.g. designing a SOUL.md for role X). Include a concrete target-role block quoting the agent's exact responsibilities.
4. **Intended reader.** Liam's values: read-only discovery, explicit approval, least privilege, claim-level accuracy, exact quotes, consistent templates, honest handling of unknowns, plain language.
5. **Strict scope.** Numbered list of exactly what is researched.
6. **Exclusions.** For SOUL.md-family subjects: NOT profile installation, config.yaml, models, providers, MCP, memory backends, plugins, cron, gateways, or general configuration, except brief sourced facts needed to understand the identity file.
7. **Important distinction.** Files with different names are not equivalent; classify each file's documented purpose (identity vs project rules vs skill). Also split identity content vs procedures that belong in a skill.
8. **Primary research questions.** Grouped: (a) Hermes SOUL.md mechanics per official docs/source; (b) comparable files per framework (Claude Code, Codex, Gemini CLI, Cursor, OpenCode, OpenClaw, GitHub Copilot, Jules, Windsurf); (c) role-specific question groups tied to the subject (interview gates, create-only bounds, source-type handling, claim verification, etc.).
9. **GitHub discovery protocol.** Filename + role-term searches; read complete files and repo context; confirm the framework actually loads the filename; commit history; license; commit-specific permalink; check for secrets; quote max 8 consecutive lines; scarcity honesty (broaden only to adjacent roles and state why).
10. **Per-example schema.** Repository, framework, filename, path, commit permalink, role, file type, what the framework loads, what the file controls, [role-specific fields], strengths, weaknesses, reusable patterns, risky patterns, license, file last changed, repo last active, excerpt (max 8 lines), why it matters, evidence status. Mark unavailable as Unknown.
11. **Cross-example analysis.** Numbered analyses tied to inspected examples; mechanism must be demonstrated, not just frequent.
12. **Required report structure.** Direct answer; terminology table across frameworks; direct examples; adjacent examples; patterns found; [role-specific model, e.g. create-only boundary model]; recommended outline (section name, purpose, questions, evidence, risks if omitted, approximate length, SOUL.md vs skill placement); writing checklist (testable items); unknowns and conflicts; source appendix.
13. **Evidence labels.** Verified fact / Analysis / Conflict / Unknown.
14. **Constraints.** Read-only; no final SOUL.md written; no state changes; no snippets-only; no secrets exposure; 8-line quote cap; commit-specific permalinks; dates on version-sensitive claims; no star rankings; plain language.
15. **Acceptance criteria.** Checkbox list mapping to every requirement above.
16. **Final self-check.** Numbered questions verifying scope discipline, evidence labels, permalinks, dates, licenses, no invention, outline evidence-backed, stopped before writing the final file.

## Verification checklist before delivering to Liam

- Scope matches the user's latest correction (identity file only for SOUL.md-family requests)
- All 16 skeleton sections present
- Exclusions explicit
- Evidence labels defined
- Ends at outline + checklist, no final SOUL.md, no install
- One fenced Markdown block, copy-ready, no file write

## Pattern E: GitHub policy/baseline discovery (endpoint-security content)

Use when the research goal is to find GitHub code that implements a security benchmark (CIS, STIG, etc.) in a format consumable by a specific management tool (Intune Settings Catalog, ADMX, GPO, SCCM, PowerShell/Graph scripts).

Distinct from Pattern D (agent identity files). The subject is a downloadable policy package, not an agent's identity definition.

### What differs from the standard skeleton

| Standard section | This pattern uses |
|---|---|
| Role (2) | "senior endpoint-management research analyst" framing, not SOUL.md mechanics |
| Objective (3) | Find importable code implementing a specific benchmark for a specific management tool |
| Intended reader (4) | Replaced by ENVIRONMENT block: fleet size, management platform, tooling available, decision state (already made vs evaluating), mobility pattern, staff count |
| Strict scope (5) | Which benchmark version & profiles are in scope (e.g. CIS L1/L2/BitLocker for Win 11 v3.x); must include a K-12 impact lens requirement (flag which level-2/BitLocker recs break student login, OneDrive/KFM, printing, take-home use) |
| Exclusions (6) | WHAT is excluded: paid-only content (CIS WorkBench, CIS-CAT Pro), other OS/framework benchmarks, alternatives evaluation, pricing discussion |
| Primary research questions (8) | Replaced by GitHub discovery protocol: list of search terms, inspection of actual repo files (not README), cross-check claimed version against file contents, open-issues red flags |
| Per-example schema (10) | Replaced by vetting schema: exact GitHub URL + permalink, license, artifact type (Settings Catalog JSON / ADMX / PowerShell/Graph / mixed), benchmark version verified in files, last commit date + activity, import tooling/steps required, direct file quotes (8-line cap with commit-specific permalink), known issues or gaps |
| Cross-example analysis (11) | Replaced by ranking: rank by fit to the user's import workflow (single admin, tool available, fleet size)
- Top recommendation with full vetting + "how to import" note
- Runner-ups (one line each)
- Not Recommended or Suspicious (repos that fail vetting, with reason) |
| Required report structure (12) | Overview + Method; Evidence Legend; Ranked Recommendations; Runner-ups; Not Recommended or Suspicious; K-12 Impact Flags (cross-cutting list by CIS rule ID); Disputed and Unverifiable; Limitations; Sources Appendix; Self-Check |
| Target-role block (3) | Absent — replaced by the ENVIRONMENT block |

### Additional constraints to embed in the prompt

- No paid services, no commercial licenses, no sign-ups to evaluate.
- If the decision to use this benchmark via this tool is already made, embed an explicit "Do NOT evaluate alternatives. Do not compare against other baselines. Do not price anything." directive.
- The "How to import" note per recommendation must name concrete steps (upload JSON via Settings Catalog, run PowerShell against Graph API, import ADMX via admin center) — not just "use Intune to import."
- **Benchmark-naming precision is critical.** The CIS Windows 11 *Enterprise* benchmark is designed for GPO-managed AD-domain-joined devices. The CIS Microsoft Intune for Windows 11 benchmark is the correct target for Intune-managed, Entra-joined fleets. These are separate publications with different scopes. When the management platform is Intune, the prompt must explicitly redirect the researcher from the Enterprise benchmark to the Intune benchmark — or it will find repos targeting the wrong one. Bake this redirect into the Scope section.

### Recurring pitfall: phantom repos

A repo with an on-point README may contain empty or broken policy files. Inspection of actual file contents is mandatory — README-skim disqualifies the finding. Enforce with the commit-specific permalink requirement.

### Subclass: specification-driven policy generators

Some repos are tools, not pre-built exports — they require the user to independently obtain the official benchmark document (e.g. CIS PDF from cisecurity.org) and run a generator to produce the policies. Distinguish these in the deliverable:

- **In the prompt**: add a search class for generator tools in addition to pre-built JSON/script repos. The vetting schema for a generator should note: what it generates, what input it requires (which document, version, format), whether it runs offline or needs tenant access, and whether the generated output is in native Intune import format.
- **In the per-repo recommendation**: state the acquisition requirement explicitly (e.g. "user must download the CIS Intune for Windows 11 v5.0.0 PDF from cisecurity.org (free for non-commercial use)").
- **Ranking implication**: a generator that produces the current benchmark version generally outranks pre-built repos stuck on older versions, despite the higher setup friction. State this trade-off in the ranking rationale.
