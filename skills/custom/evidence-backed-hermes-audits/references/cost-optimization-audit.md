# Cost-Optimization Audit

Use in the read-only audit phase when the user asks to reduce cost / simplify / prune a
multi-profile Hermes install. Complements `audit-probes.md` (which is about hygiene/usage);
this one is about **where the money and complexity actually live**, and how to prove it from
local evidence without inventing figures.

## Principle: never invent dollars
All hard currency figures must come from the user's own provider statements (OpenRouter /
Claude / Codex etc.). The auditor's job is to identify the **cost drivers from local model/usage
evidence** and hand the user a measurement plan for the actual dollars. Label every estimate
`[ESTIMATE]`/`[ASSUMPTION]`; mark anything read directly `[CONFIRMED]`.

## 1. Biggest lever — per-profile model usage (the recurring-cost driver)
Premium-model pinning across specialists dwarfs almost everything else on a per-token basis.
Read which models each profile actually used from its own `state.db` sessions table:

```bash
for d in /home/liam/.hermes/profiles/*/; do
  n=$(basename "$d"); db="$d/state.db"; [ -f "$db" ] || continue
  python3 -c "
import sqlite3
c=sqlite3.connect('file:/home/liam/.hermes/profiles/$n/state.db?mode=ro',uri=True)
try:
    cols=[r[1] for r in c.execute('PRAGMA table_info(sessions)')]
    mc='model' if 'model' in cols else ('model_name' if 'model_name' in cols else None)
    if not mc: print('$n','(no model col)'); raise SystemExit
    rows=c.execute(f'SELECT {mc},COUNT(*) FROM sessions GROUP BY {mc} ORDER BY 2 DESC').fetchall()
    print('$n:', ', '.join('%s x%s'%(m,ct) for m,ct in rows[:6]))
except Exception as e: print('$n ERR',e)
"
done
```
Interpretation: a profile whose model list is dominated by cheap models (deepseek-v4-flash,
z-ai/glm-5.2) is already cost-lean; a profile pinned to premium family (e.g. gpt-5.6-terra/luna,
claude-sonnet, deepseek-v4-pro) is a re-tiering candidate. **Even the main interactive profile can
quietly burn premium calls** — flag mixed cheap+premium mixes for model discipline.

**Re-tiering rule of thumb:** keep premium only on heavy-reasoning profiles (deep research,
security threat detection) where output quality is proven worth it; pin routine specialists and
delegated pipeline work to a budget model. This is usually the single largest savings lever, but
confirm the real magnitude against the provider bill before promising figures.

## 2. Dead-provider-key detection (cost + attack-surface reduction)
`.env` frequently carries keys for providers that **no session ever used**. Prove it the same way
per-profile model logs show no `provider/model` for that provider:

1. List provider keys present (names only, never values): `sed -E 's/=.*/=<set>/' .env`
2. Cross-reference every `*_API_KEY`/`*_BASE_URL` against the union of all `model` values seen in
   step 1 and against config `model.provider`.
3. Any key whose provider never appears = a dead key → recommend removing it (reduces recurring
   attack surface and credential sprawl; no cost, reversible). Watch common shorthands: OpenRouter
   prefixes models as `openai/...`, `anthropic/...`, `deepseek/...`; a bare `gpt-...` may mean a
   non-OpenRouter provider — label ambiguity, don't guess.

## 3. CLI-agent skill sprawl (per-run billing)
`claude-code`, `codex`, `opencode` skills each bill per run when exercised. If a user pays
Claude + Codex + OpenRouter, they may not need all three CLI skills. Rule: keep the one they
actually pay for and run; restrict/disable the others. Recommend a 14–30 day disable-and-monitor
before permanent removal. Evidence is provider-bill attribution plus which CLI skill is actually
cited in session history.

## 4. Skill-library duplication = big complexity/maintenance lever
The same generic bundle (e.g. `apple, creative, data-science, email, github, media, mlops,
note-taking, productivity, research, smart-home, social-media, software-development, yuanbao`) is
frequently copied to `SKILL.md` level into every profile. Measure it:

```bash
for d in /home/liam/.hermes/profiles/*/; do
  n=$(basename "$d"); echo "$n: $(find "$d/skills" -name SKILL.md 2>/dev/null | wc -l)"
done
du -sh /home/liam/.hermes/profiles/*/skills 2>/dev/null | sort -rh | head
```
A SKILL.md count in the hundreds (905) almost always means full generic-bundle duplication, not
hundreds of real tuned skills. Recommendation: rely on the shared/canonical skills library; keep
only profile-*distinctive* skills per profile. Treat the huge generic bundles as ONE systematic
finding (dedupe) rather than auditing each file. The distinctive (non-bundle) skills per profile are
what actually deserve individual keep/merge/remove classification.

## Cost-analysis output structure
Split into: **low-risk savings** (reversible — dead keys, dead profiles, dir cleanup),
**test-first savings** (disable 14–30 days then monitor — CLI skills, low-use skills),
**higher-impact** (model re-tiering — bigger savings, more workflow risk). Tie each to
test-period + rollback; never remove on weak evidence.

## Pitfall: memory is not live state
Persistent memory / a prior parallel session frequently claims cleanup already happened
(e.g. "frontend-engineer slimmed 73→22"). **Always re-verify against the live disk before
reporting or acting** — many recommendations end up not-yet-applied. If memory and live evidence
disagree, trust the live evidence and say so explicitly (it also protects the approval boundary:
tell the user nothing is applied yet, it's all pending their sign-off).
