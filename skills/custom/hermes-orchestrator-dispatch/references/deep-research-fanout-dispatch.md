# Deep-research fan-out dispatch — validated pattern and failure log

Validated 2026-08-30 on a 10-section SOUL.md research report (deep-research brief
with ~19 acceptance criteria). Model for children: z-ai/glm-5.3-flash.

## Contract shape that worked (3 parallel tasks, all sections landed)

Each task context contained:
1. Role framing ("skeptical technical research analyst") + read-only constraint.
2. The target role definition to judge example relevance against.
3. METHOD: fetch COMPLETE files from raw.githubusercontent.com / official docs —
   never judge from snippets; discovery via grep.app API, DuckDuckGo HTML
   (html.duckduckgo.com/html/?q=), GitHub REST API; commit permalinks via
   `api.github.com/repos/<o>/<r>/commits?path=<p>&per_page=1`.
4. Evidence labels per claim: Verified fact / Analysis / Conflict / Unknown;
   "never fabricate; label unknowns"; "report searches attempted and counts."
5. Exact deliverable subsections with per-example fields.
6. "Never write the final artifact" guard when the report must stop before it.

## Failure log

1. **Empty final deliverable (`"All"`, `"#"`, `"##"`)** — subagent completed its
   research (transcript full of verified fetches) but final message was a stub.
   Happened 3x across two different tasks; one explicit "final message must BE
   the deliverable" requirement did NOT fix it. A read-budget cap ("after ≤6 file
   reads, STOP and WRITE") also did not fix it. Do not burn more than ~3 attempts.
2. **Batch crash** — "Delegation owner exited before recording a terminal result"
   at ~3 min, both children killed mid-run with healthy transcripts. Transient:
   re-dispatch same contract; children re-did the work fine.
3. **Recovery that worked**: read the failed task's transcript
   (`cache/delegation/live/<id>/task-N.log`) — it contains the fetch commands,
   blob SHAs, dates, and fetched file contents, which are independently usable as
   verified evidence. Then inspect the 1-2 key source files yourself and assemble
   the missing section, labeled "orchestrator-assembled" in the final report.

## Recovery details from the failed run (verified evidence worth reusing)

- addyosmani/agent-skills `skills/interview-me/SKILL.md` — MIT; commit c4ad449
  (2026-05-20). Interview pattern: one question at a time with GUESS attached;
  hypothesis+confidence number before first question (reason required <70%);
  stop condition = "predict the user's reaction to the next three questions"
  (~95%); restate gate with Outcome/User/Why-now/Success/Constraint/Out-of-scope;
  explicit-yes definition ("whatever you think"/"sounds good" are not yes).
- openai/skills `skills/.system/skill-creator/SKILL.md` — commit 4ab6e0f (2026-02-09),
  repo license null.
- anthropics/skills `skills/skill-creator/SKILL.md` — commit b0cbd3d (2026-03-06):
  eval-driven validation (with/without baselines, human views raw outputs before
  judging), report template, "Copy to a writeable location before editing".
- JBurlison/MetaPrompts `.github/agents/ai-builder.md` — commit 50c1438 (2026-02-19),
  license not identified; approval gate + collision-check Step 0 + quality
  checklist; 31 KB counter-example for identity-file bloat.
- Twynzen/soul-md README — CC BY 4.0; commit 3a87c10 (2026-05-04); NEVER-with-reason,
  Authority Bounds, drift-within-~8-turns (COLM 2024, secondhand), re-anchoring.
- grep.app API intermittently blocked by Vercel checkpoint; unauthenticated GitHub
  code search returns 401 — corpus claims must be scoped to fetched sources.
