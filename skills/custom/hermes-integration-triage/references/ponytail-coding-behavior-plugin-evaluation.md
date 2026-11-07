# Ponytail (DietrichGebert/ponytail) — coding-behavior plugin evaluation

Worked example (2026-08): skeptical evaluation of a candidate coding-behavior plugin for
Liam's Hermes setup. Two reusable techniques came out of it: **verifying a claimed Hermes
integration is real (not hallucinated)** and **reading an AI-tool benchmark claim honestly**.

## What ponytail is
A prompt/skill plugin that makes an agent write minimal code: a "ladder" (YAGNI → reuse in
codebase → stdlib → native platform feature → installed dependency → one line → minimum).
Ships as rules/AGENTS.md, skills, and plugins for ~15 agents (Claude Code, Codex, Copilot,
Gemini, Qoder, Antigravity, Hermes, Devin, OpenClaw, OpenCode, pi, Swival, ...).

## Verdict delivered (summarized)
- Hermes integration is **REAL and verified against live Hermes v0.20.0 source** — not hallucinated.
- Headline numbers (`-54% LOC, -20% cost, -27% time, 100% safe`) are honestly *measured*
  (the benchmark is unusually self-critical) but scoped to **Haiku 4.5, ONE repo
  (fastapi/full-stack-fastapi-template), n=4**. They do NOT generalize on their own.
- The `-20% cost / -27% time / -22% tokens` lines are the LEAST transferable to DeepSeek
  (a terse-reasoning model). The repo's own README warns: on a reasoning model that spends
  thinking tokens deliberating the ladder rungs, "it can go the other way" (it does on GPT-5.5).
  → **Do not promise cost savings on a reasoning model.**
- For Liam's workloads (short-to-medium PowerShell / Python / K-12 automation scripts) the
  value is MODERATE: his scripts are mostly already-minimal (the "near-zero" side of their own
  benchmark), but the native-tool rung has real de-bloat value (e.g. "GAM's builtin does it,
  don't wrap it in Python"). Not the headline -54%.
- Safety claim is genuine: the skill explicitly forbids cutting trust-boundary validation,
  data-loss handling, security, accessibility; and the benchmark EXECUTES produced code
  against adversarial input (20/20 safe) — while a naive "one-liners" prompt dropped a guard (19/20).
- No overlap with the user's installed `caveman` (prose compression) — ponytail is code/build
  minimization; complementary by design (the repo's own benchmark runs caveman as a control arm).
- Longevity concern: 97k stars for an 8-week-old repo + a 15-integration surface + "sponsors/
  waitlist" marketing = reads as aggressively marketed/possibly astroturfed. Trial, don't trust.

## Technique 1 — Verify a claimed Hermes plugin integration is real (not hallucinated)
Don't trust the README's `hermes plugins install <owner/repo> --enable` and hook/skill claims.
Cross-check every surface against the *installed* Hermes (read-only, no install needed):

```bash
hermes --version
hermes plugins --help                      # confirm 'plugins install' subcommand exists
hermes plugins install --help              # confirm: identifier = "Git URL or owner/repo",
                                           #   --enable flag, --no-enable, --force
# Now verify API surfaces against the actual source tree:
cd <install dir>  # e.g. $(dirname $(readlink -f $(which hermes)))/../hermes-agent
grep -rInE "plugin\.yaml|register_hook|register_skill|register_command|inject_message" hermes_cli/plugins.py
```

Checklist of surfaces to confirm:
- **Install command** exists with `owner/repo` shorthand + `--enable`. (plugins_cmd.py)
- **Manifest** — plugin dir must contain `plugin.yaml` (or `plugin.yml`) AND `__init__.py`.
  (plugins.py:19; plugins_cmd.py:593)
- **Entrypoint** — loader calls `getattr(module, "register")` on the module, i.e. the plugin's
  `__init__.py` defines `register(ctx)`. (plugins.py:20, 1791)
- **Hook names** — confirm the exact names the plugin registers are real hook events. Grep the
  named-hook list in `hermes_cli/plugins.py` (e.g. `pre_llm_call`, `pre_gateway_dispatch`,
  `pre_tool_call`, `pre_verify`...). For `pre_llm_call`, plugins may return `{"context": ...}`;
  for `pre_gateway_dispatch`, they may return `{"action":"rewrite","text":...}`.
- **Manifest fields** — confirm optional fields like `provides_hooks` exist in `PluginManifest`
  (plugins.py:290, 1661).
- **PluginContext methods** — `register_skill`, `register_hook`, `register_command`,
  `inject_message` all exist on `PluginContext`.
- **Skill namespace** — `register_skill` namespaces skills as `{plugin_name}:{name}`; so a repo
  claiming "registers skills as `ponytail:`" is confirmed by that method's contract, not by trust.
- **A passing integration test in the repo** is a bonus signal. Ponytail ships
  `tests/hermes-plugin.test.js` that imports its `__init__.py` and asserts all skills/hooks/
  commands + manifest consistency. If the repo has such a test, it strongly indicates the
  integration is real and exercised.

If ALL these line up against the LIVE source, the Hermes integration is genuine. If any hook
name or method doesn't exist in `plugins.py`, treat the claim as unverified/likely hallucinated.

## Technique 2 — Skeptically read an AI-tool benchmark claim
When a repo or README claims "X% less code / Y% cheaper / Z% faster / 100% safe":
- **Find the raw methodology, not the summary.** Look for `benchmarks/results/*.md` and the
  actual harness (`*.py`, `*.js`, `promptfooconfig.yaml`). Read the per-task tables, not the headline.
- **Record the measurement scope:** how many runs (n), how many tasks, HOW MANY REPOS, which
  model(s), which engine. n=4 / 12 tasks / 1 repo / 1 model is a *snapshot*, not a law.
- **Check if the numbers generalize to the USER's model/provider.** Benchmarks measured on
  Claude/Haiku (verbose/compliant) do NOT automatically transfer to a terse-reasoning model
  (DeepSeek-v4, GPT-5.5): a "minimize" ladder can make a reasoning model SPEND thinking tokens,
  INVERTING the cost/time claim. Read whether the README itself discloses this.
- **Separate LOC reduction from cost/time.** LOC reduction (anti-over-engineering discipline)
  usually transfers across models (it's a prompt effect); token/cost/time savings usually do NOT
  (they're derived per-model).
- **Was safety actually measured?** Does the harness EXECUTE produced code against adversarial
  input (path traversal, SQLi, forged token, malformed CSV)? "100% safe" backed by executed checks
  is meaningful; a bare claim is not. Also compare against a naive re-implementation (e.g. a
  7-word "prefer one-liners" prompt) — a good benchmark shows the naive version drops a guard.
- **Honesty signals:** did they RETRACT/correct their own earlier inflated numbers in response to
  critique (e.g. issue #126)? Did they find and publish their OWN methodological bug (e.g. a hook
  firing across all arms contaminating the baseline)? That's the mark of a trustworthy measurement.
- **Map wins to the user's workload.** Huge wins are often concentrated in one over-build trap
  (e.g. date-picker 404→23 lines via native `<input type=date>`). A user whose work has no such
  trap (K-12 admin PowerShell/Python scripts) is on the "near-zero" side of their own table.
- **Format the verdict with confidence levels and separate CONFIRMED vs UNVERIFIED.** End with a
  clear adopt / trial / reject recommendation.

## Reusable red flags for tool-adoption triage
- **Implausible star count for repo age** (e.g. 97k stars in 8 weeks) + "sponsors/waitlist"
  marketing + a very wide integration surface (15+ agents) → likely astroturfed / heavily
  marketed single-author project. Doesn't make it broken, but lowers confidence in longevity.
- **"100% safe" without an executed adversarial harness** → treat as a claim, not a fact.
- **Cost-savings claims with no model-specific disclosure** → tell the user they may not get them.
