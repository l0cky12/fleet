# Research dispatch: "find a better alternative to X (deployable via Y)"

Worked pattern from a "CCleaner alternative → silently deployable via Intune" task
(2026-08). Reusable for any "find an alternative tool / product to X" research asked
with a deployment/constraint tail (Intune, silent install, free-only, etc.).

## 1. Align before dispatching (one question at a time)

Walk the decision tree, ONE question per turn, each with a recommended answer so the
user can agree/refine. The order that unblocked the research fastest:

1. **The actual problem** — what is <incumbent tool> doing for you *today*?
   (e.g. "freeing disk space" vs "registry cleaning" — registry cleaning is out-of-scope
   snake oil on Win10/11, so naming the real problem immediately narrows the field.)
2. **Direction** — native/built-in tooling vs a third-party tool you deploy.
3. **Budget/licensing** — free/open-source vs paid per-device.
4. **Run model** — scheduled/automatic vs on-demand vs "just research options, timing later".

Then write a short **brief**: objective, constraints, deliverable-for-now, and get an
explicit "yes — dispatch" before spending research effort. Also search
honcho/session_search FIRST for any prior work on the same tool (none → proceed).

## 2. Pre-dispatch environment gaffs to avoid

- The static orchestrator registry lists `deep-researcher`; the INSTALLED profile is
  `oracle`. Verify with `hermes profile list` — a dispatch to a nonexistent name fails.
- `delegate_task` does NOT route to a named Hermes profile; it spawns a leaf subagent on
  the parent model. Your "routing" = the self-contained context + contract you write.
- Web is **curl-only** here (no `web_search`/`web_fetch`). Pre-flight internet reachability
  so you don't dispatch a doomed task:
  ```
  curl -sS -m 15 -A "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36" -o /dev/null -w "HTTP %{http_code}\n" "https://<target>/"
  ```

## 3. Delegation contract shape

Leaf subagent, self-contained context covering: headless/curl reality, the deployment
target (so Intune-fit judgments are concrete), constraints (free-only, silent+scriptable),
candidate seed list, and OUTPUT: ranked shortlist + comparison table + packaging path +
exact cited URLs + explicit unresolved items.

`output_schema` (forgiving — only require fields you'll actually read):
```json
{
  "required": ["top_recommendation","shortlist","comparison_table","intune_packaging_path","sources_verified","unresolved_items"],
  "type": "object",
  "properties": {
    "top_recommendation": {"type":"string"},
    "shortlist": {"type":"array","items":{"type":"object","properties":{
      "name":{},"version":{},"license":{},"silent_install":{},"scriptable_cli":{},
      "maintained":{},"bundled_junk":{},"reclaims":{},"pitfalls":{},"source_urls":{"type":"array","items":{"type":"string"}}}}},
    "comparison_table": {"type":"string"},
    "intune_packaging_path": {"type":"string"},
    "sources_verified": {"type":"array","items":{"type":"string"}},
    "unresolved_items": {"type":"array","items":{"type":"string"}}
  }
}
```

## 4. The verify-mandate (anti-hallucination)

Bake into the goal, verbatim-ish: cite exact URLs for every material claim; confirm each
tool's license, silent-install switch, and CLI mode against a PRIMARY source; never
fabricate a switch/version; if a vendor page is JS-rendered/bot-blocked, say so and use
the archived/alternate source and LABEL it. And after the result re-enters, re-check the
silent switches / versions / licenses yourself against the cited URLs before reporting.

## 5. Why this matters

A same-model leaf subagent has no independent world knowledge over the parent — without a
verify-mandate it will pattern-complete plausible version numbers and installer switches.
The mandate + your own spot-check is what separates evidence from a confident hallucination,
and it's why "better than CCleaner" gets judged on reputation/trust (2017 supply-chain
compromise, forced bundling/telemetry) rather than just "a different cleaner exists."