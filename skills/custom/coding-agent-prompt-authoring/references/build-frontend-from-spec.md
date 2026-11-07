# Building a Multi-Screen Frontend from a Spec + Design Reference (claude -p)

When the deliverable is a whole browser frontend that must reproduce a specific
visual design language AND talk to a real backend, this is the reliable loop
(validated building a React+Vite+TS Calorie tracker against a FastAPI backend).
Pairs with `scaffold-project-with-coding-agent.md` (backend variant). All code
comes from real `claude -p` runs; the operator verifies independently.

## 1. Gather the source of truth BEFORE writing the prompt

**Extract the design language from the static "Direction" HTML reference.**
Design references are often one big HTML file. `read_file` refuses large /
long-single-line / emoji-heavy HTML as "binary". Workaround — slice it with
python regex instead of reading the whole thing:
```bash
python3 -c "
import re
d=open('design-dir/direction-b.html',encoding='utf-8').read()
css=re.search(r'<style>(.*?)</style>',d,re.S).group(1)
print(css[0:6000])          # tokens: --accent --paper --surface tints radii shadows
print(css[6000:14000])      # component classes (.card .btn .method-grid .dropzone ...)
print(css[14000:])          # later screens (.bar/.bar-fill .kpi .entry .nudge...) + media queries
sec=re.search(r'<script>(.*?)</script>',d,re.S).group(1)
i=sec.find('function drawChart'); print(sec[i:i+2400])   # chart geometry
j=sec.find('function smoothPath'); print(sec[j:j+900])   # monotone cubic smoothing
"
```
Copy the CSS-variable tokens and key class names VERBATIM into the prompt — the
agent then writes `index.css` that matches. Also copy any non-trivial JS
algorithm you need to reproduce (e.g. the reference's **monotone-cubic `smoothPath`**
used for a non-jagged line chart) so the agent ports it instead of inventing one.

**Confirm the API contract from the backend source, not the abbreviated spec**
**list.** Read `backend/schemas.py` (Pydantic request/response models) + the
routers. Embed the exact endpoint paths and JSON shapes into the prompt verbatim.
Hand-editing the types for every screen by hand is error-prone — you want ONE
authoritative `types.ts` generated from the confirmed shapes.

**Operationally confirm the contract too** (cheap, catches mismatches): boot the
real backend on a throwaway port and curl-probe every endpoint the client will
use — login with a cookie jar, goals set + targets (check the literal disclaimer
string), weight POST in lb → confirm kg conversion, trend, search empty-query,
insights. Then kill the server and delete the temp DB/cookies/db file so the repo
stays clean.

## 2. Write the prompt as a file, not an inline flag

A big frontend prompt is thousands of tokens. Write it to `.claude/prompt-N.txt`
and run:
```bash
claude -p "$(cat .claude/prompt-N.txt)" --allowedTools 'Read,Write,Edit,Bash' --max-turns 60 --output-format text
```
(No JSON output/schema needed for a build-and-verify task — just text.)

## 3. Two-phase split for a large frontend (stub-panel pattern)

One giant run is slow and likely to be killed partway. Split by COUPLING, and
structure so the second run needs no caller rewiring:

- **Run 1** — scaffold (Vite template or `npm create vite`), all design-token CSS,
  the API `types.ts`/client, and every screen EXCEPT the complicated sub-flows
  (photo uploads). For those, emit dedicated panel components with a **fixed prop
  contract** and clear placeholder rendering (e.g. `LabelPanel`, `PlatePanel`
  exposing `onUseFood(hit)`, `onLogEntries(reqs)`, `notify`, `date`).
- **Run 2** — fill in the placeholders fully. Keep the prop contract IDENTICAL so
  the caller needs no edits. Tell the agent what props already exist and the
  exact endpoints/shapes to hit. Instruct it to update any UI badges ("Coming
  next" → "Ready").

## 4. Run in background; close the build gate yourself

```bash
# background=true + notify_on_complete=true (a full build exceeds the 600s fg ceiling)
# then process(action='wait') and poll the file tree for progress mid-run.
```
Never trust the agent's "build passed" claim. Independently run, from the project:
```bash
npm install && npm run build
```
`npm run build` exercises `tsc -b` (typecheck) + the production bundle. Confirm
`dist/index.html` exists. Report node/npm versions, the exact build tail, and the
`dist/index.html` byte size. Fix failures via a follow-up agent run or inline
patch.

## Gotchas

- **Hermes terminal rejects inline `&` backgrounding** ("command uses '&'
  backgrounding") — do NOT append `&`; use `terminal(background=true)` +
  `notify_on_complete=true`, then `process` wait/poll.
- **Multipart uploads vs a JSON-first client helper.** If the agent's `request()`
  sets `Content-Type: application/json` whenever a body is present, a FormData
  upload breaks the multipart boundary. Instruct the agent to only set the JSON
  header when `typeof body === 'string'` (or FormData), and to `append(file,'file')`
  under the field name the backend expects.
- **Scaffold drift.** `npm create vite` may ship a newer React/TS/Vite than the
  spec names (e.g. React 19/TS 6/Vite 8 vs spec's React 18). Usually no change
  needed — just note it in the report rather than forcing a downgrade.
- **Vision is gated behind an env key.** Label/plate photo endpoints 503 when
  `OPENROUTER_API_KEY` is unset — the client must show that error message
  gracefully (via toast), not crash.
- **Network may be unavailable for the agent's own smoke test** (e.g. Open Food
  Facts fallback just flags `offline:true`). Have the agent verify via build +
  contract, not by expecting live third-party calls.