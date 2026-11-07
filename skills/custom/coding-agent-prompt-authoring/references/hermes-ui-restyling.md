# Hermes UI Restyling: Surface Identification and Workflow

Use when you need to locate and restyle an existing Hermes UI element. Covers the three rendering surfaces, the search methodology, and surface-specific constraints.

## Decision Tree: Which Surface?

```
User wants to customize a Hermes visual element
  ↓
Is the element visible in the terminal (TUI) or browser (WebUI/dashboard)?
  │
  ├─ TUI (visible in `hermes --tui`)
  │  ↓
  │  Is it a self-authored panel the user created?
  │  ├─ Yes → TUI dock widget (user `.mjs` in ~/.hermes/tui-widgets/)
  │  │         See `tui-widgets` skill for authoring, not restyling.
  │  │         Restyling = editing the `.mjs` directly.
  │  │
  │  └─ No  → Built-in overlay component (TSX in hermessource)
  │         Source: `/app/hermes-agent-src/ui-tui/src/components/`
  │         Rendering: Ink/React via `h()` createElement (no JSX)
  │         Colors: theme tokens (`t.color.*`), never hardcoded
  │         Key files: `overlayPrimitives.tsx` (UsageBars, gauges),
  │                    `subscriptionOverlay.tsx`, `billingOverlay.tsx`
  │         Data layer: Python (`agent/account_usage.py`)
  │
  └─ WebUI (browser at http://host:9119/)
     ↓
     Source: `/app/static/` (vanilla JS, CSS, HTML, served by gateway)
     Also: hermes-webui Docker container (port 8787)
     Colors: CSS variables, not theme tokens
     No React or Ink — vanilla DOM
```

## Search Methodology

When the surface is known but the exact file isn't:

1. **Extract 2-3 unique display strings** from the UI element. Pick strings unlikely in generic code: "resets monthly", "Remaining limit", "Account limits · openrouter".

2. **Search the Hermes source tree:**
   ```bash
   grep -rn "<string>" /app/hermes-agent-src/ \
     --include="*.py" --include="*.tsx" --include="*.ts" --include="*.js" \
     2>/dev/null | grep -v node_modules | grep -v tests
   ```

3. **Trace from data to rendering:**
   - Python match = data layer (generates text lines sent to renderer)
   - TSX match = rendering component (layout, bars, card structure)
   - Only Python match? Check `apps/desktop/src/` or `/app/static/`

4. **Confirm the exact file** by reading the TSX component to verify it renders the exact element from the screenshot.

## Surface-Specific Constraints

| Surface | Edit target | Toolchain | Color system | Render API |
|---|---|---|---|---|
| TUI built-in overlay | `ui-tui/src/components/*.tsx` | TypeScript, compiled bundle | `t.color.*` theme tokens | `h()` createElement (no JSX) |
| TUI dock widget | `~/.hermes/tui-widgets/*.mjs` | Plain ESM, hot-loaded | `t.color.*` theme tokens | `h()` createElement (from sdk) |
| Web dashboard | `/app/static/*.js` | Vanilla JS, bundled | CSS variables | Direct DOM manipulation |
| Desktop app | `apps/desktop/src/*.tsx` | React + JSX, compiled bundle | Theme object | JSX/TSX |

## Prompt Examples by Surface

### TUI Built-in Overlay (e.g., Usage card)

"Edit `/app/hermes-agent-src/ui-tui/src/components/overlayPrimitives.tsx`. The UsageBars component renders an OpenRouter spend card with a gauge, labels, and API key totals. Current defects: dead space below content (~70% of card), green bar fills toward used (ambiguous — green usually means good), flat hierarchy (all text same muted color). Changes: compact layout to 12 rows max, invert bar semantics (fill toward remaining, green = good), emphasize dollar amount (brighter/brighter token), label refresh icon with inline text. Constraints: theme tokens only via `t.color.*`, no data-layer changes, no feature additions, no hardcoded sizes that break at different widths."

### Web Dashboard Widget

"Edit `/app/static/panels.js`. The insights panel ... [similar structure]"

## Pitfalls

1. **Surface misidentification.** A TUI overlay and a TUI dock widget look similar but live in completely different codebases and edit workflows. Confirm by checking whether the element appears alongside the session transcript (overlay) or in the dock strip (dock widget).
2. **Skipping the search for data layer.** The Python data layer (`agent/account_usage.py`) generates the exact strings. Changing the TSX rendering alone won't fix the data source — restyling only touches the visual component.
3. **Hardcoded colors in the prompt.** Even for test/draft purposes, specifying hex codes creates review friction. Map desired colors to theme tokens: `label` for emphasis, `muted` for secondary, `ok` for positive fill, `warn` for caution.
4. **Assuming restart pattern.** TUI overlays require a full `hermes --tui` restart to see changes (they're compiled into the bundle). Dock widgets hot-reload on save. Web dashboard: browser refresh. State the required reload in the prompt evidence section.
