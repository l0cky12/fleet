# Multi-pass profile audit contract

## When this fits

A Hermes profile needs a deep, read-only audit — not one review pass, but multiple
analytical passes over the **same full surface** where each pass applies a different
lens and must find strictly new issues. Used for: frontend, backend, ops specialist
profiles before upgrades, security reviews, or when a profile is misbehaving in ways
a single pass can't diagnose.

## Dispatch method

Write the contract to a file and dispatch to the reviewer profile (`argus`) in print mode:

```
HERMES_PROFILE=argus hermes -z "$(cat /tmp/<audit>-prompt.md)" > /tmp/<audit>-out.txt 2>&1
```

Generous timeout (5400s = 90 min for 6 passes). Gateway can be stopped — `hermes -z`
works without it.

## Contract structure (six-pass full-surface sweep)

### Invariant (user preference, validated this session)

**Every pass sweeps the SAME set of files in full:** SOUL.md, config.yaml, every skill,
every MCP server definition, every tool the profile exposes. Passes are NOT split by
file — the lens changes, not the scope. This prevents surface-splitting blind spots.

### The six passes

| Pass | Lens | What it hunts |
|------|------|--------------|
| 1 — Literal defects | Mechanical soundness | YAML parse errors, dead paths, commands that don't resolve (`command -v`), broken references, frontmatter-vs-body mismatches, stale names/dates/versions |
| 2 — Contradictions | Internal consistency | Rules in SOUL.md vs permissions in config.yaml, conflicting skill instructions, MCP scope vs what skills assume, promises without tool support, trust-hierarchy text vs bypassable tools |
| 3 — Security & privilege | Attack surface | Over-broad tools without approval gates, side-effecting calls from unguarded skills, MCP servers with excess scope, plaintext secrets, bash/curl/eval injection paths, trust-hierarchy gaps |
| 4 — Efficacy | Fit-for-purpose | Skills that never load (description quality/triggers), unused MCP servers burning context, missing tools for the role (a11y, design tokens, testing for a frontend profile), mismatched model choices, broken cron references |
| 5 — Depth audit | Second-order consequences | Right-alone-wrong-together rule combinations, implicit assumptions (working dir, sibling profile names, network access), silent-change triggers (hardcoded paths vs relocatable profile), precedence ambiguity (SOUL.md vs config.yaml vs skill — does the profile state who wins?) |
| 6 — Fresh-eyes residual | Oversight sweep | File types and dirs outside the four headline items (bin/, cron/, home/, docs/, distribution files), character-level issues (encoding, truncated lines, trailing content after YAML end), anything previously classified "minor, skip" — now must be judged |

### Per-pass method

1. Load accumulated findings list. Read SOUL.md fully, config.yaml fully, then pass-relevant slices.
2. Validate mechanically where possible (YAML parse, `command -v`, doc cross-check).
3. Read manually — tool output alone is not a finding.
4. Cite `file:line` for every finding.
5. End pass with a distinctness check per finding: why it is not a duplicate of any prior finding. "Same file, different bug" is valid. "Same bug, reworded" is not.
6. An honest "nothing new this pass" beats padding, but only after a genuine full sweep.

### Output contract per finding

```
PASS # | file:line | severity (Critical / Important / Notable)
What's wrong (one sentence) → root cause with quoted evidence →
PROPOSED change (diff-style, "PROPOSED — NOT APPLIED") → how to verify.
```

Four sections in the final report:
1. Severity-sorted combined table (all 6 passes)
2. Distinctness check — one line per finding on why it isn't a duplicate
3. "Could not check" list (blocked by read-only)
4. Improvement opportunities — prioritized upgrades (add/change/tune), NOT pseudo-findings

## Hard gates

- READ ONLY: no edits, writes, restarts, installs, cron changes, not even "obvious cleanups".
- Secrets/tokens: file + line only, never the value.
- Unverified claims: MUST be labeled "HYPOTHESIS — needs verification".
- A pass returning zero new findings must say so explicitly, not pad or reword.

## Pitfalls

- **First pass misses the obvious.** Pass 1 (literal defects) catches parse errors and dead
  paths; contradictions (Pass 2) need a separate sweep because Pass 1 won't flag them.
- **Six passes on Claude Opus = ~$5-8.** This is a 90-minute inference job, not a cheap
  review. Budget accordingly.
- **Output is truncated return from hermes -z if the prompt dwarfs the output window.**
  The output file lands complete on disk; read it with `read_file(path="/tmp/<job>-out.txt", offset=1)`
  not a summary glance.
- **The dispatch profile (argus) must exist and have the right tool permissions.** Check
  `hermes profile list` first — review/audit tasks need read-only file tools and the
  kanban board viewer at minimum.
