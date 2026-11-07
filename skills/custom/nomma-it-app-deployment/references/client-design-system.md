# NOMMA IT App — Client Design System & Frontend Polish

Reference for any scoped frontend/visual redesign pass on the client (`src/**` only).
All UI is Tailwind v4 utility-first via semantic tokens defined in `src/index.css`.

## Tokens (@theme in src/index.css)
- **Mode-aware semantic colors** via `--color-*` CSS vars declared in `:root` (light) and
  `.dark` (dark), swapped by `@custom-variant dark (&:where(.dark, .dark *))`:
  - Surfaces: `surface`, `surface-secondary`, `surface-tertiary`, `surface-elevated`
  - Text: `on-surface`, `on-surface-secondary`, `on-surface-tertiary`, `on-surface-inverse`
  - Lines: `border`, `border-subtle`
  - Brand/action: `interactive`, `interactive-hover`, `on-interactive`, `stripe`, `spinner`
  - Sidebar: `sidebar-bg`, `sidebar-active`, `sidebar-active-text`, `sidebar-text`, `sidebar-hover`
  - Status: `success-bg/-text`, `error-bg/-text`, `info-bg/-text`, `warning-bg/-text/-border`
  - Form: `input-bg`, `input-border`, `input-text`, `input-placeholder`, `ring-focus`
- **Shadows**: `--shadow-card`, `--shadow-card-hover`, `--shadow-popover` → utilities
  `shadow-card`, `shadow-card-hover`, `shadow-popover`.
- Base layer adds: global `focus-visible` ring, themed scrollbars, smooth theme transitions
  (`transition` on `*`; suppress with `.no-transitions`), system font `Inter`.

## Shared components (src/components)
`PageHeader`, `Spinner` (+ `InlineSpinner`), `EmptyState`, `AppLayout` (sidebar/Outlet),
`WorkflowShell`, `DashboardTile`, `WorkflowTile`, `StepIndicator`. Prefer these instead of
re-inventing per-page headers/loaders/empty states.

## Cohesion rules of thumb
- **Elevated card**: `rounded-2xl border border-border-subtle bg-surface-elevated p-5|6|8 shadow-card`.
- **Form inputs / textareas / buttons** on an elevated background keep `shadow-sm` — do NOT
  apply `shadow-card` to them (no input shadow token exists).
- **Status badges**: semantic color utilities WITH dark variants, e.g.
  `bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-300`.
- **Dropdowns/popovers**: `shadow-lg` is intentional/harmless (existing pattern).

## Applying a token across many surfaces (surgical, test-safe)
The most common cohesion gap found when "finishing" a redesign: elevated cards land on the
Tailwind default `shadow-sm` while the brand `shadow-card` token exists. To unify cards
without touching inputs, per file use `replace_all` on the exact card substring:
- `bg-surface-elevated p-6 shadow-sm` → `... p-6 shadow-card` (the dominant card)
- other paddings: `p-4` / `p-5` / `p-8` variants
- centered success/empty cards: `bg-surface-elevated p-8 text-center shadow-sm`
- alert cards: `bg-red-500/5 p-8 shadow-sm`
- shared string consts: `const card = "rounded-2xl ... p-6 shadow-sm"` (Consumables.tsx)
- **Skip** any line containing `bg-input-bg` (inputs) and plain button/selected-row helpers —
  keep those on `shadow-sm`.

Why it is test-safe: vitest integration tests assert rendered **text and roles**, not
Tailwind classNames, so class-string substitution cannot break them (verified: 21 files /
176 tests stayed green after a full 14-file shadow pass). `shadow-card` is a real Tailwind v4
utility because `--shadow-card` is defined in `@theme`; existing tile surfaces already use it.

## Verification for a standalone frontend pass (NO deploy)
Run from repo root with `node_modules/.bin/*` — `npm run` is profile-pinned and breaks with
`MODULE_NOT_FOUND` on `/home/liam/.local/dist/npm.js`, so invoke bins directly. Required gates:
- `node_modules/.bin/tsc -b` → exit 0
- `node_modules/.bin/vite build` → exit 0. The harness may flag it as a long-lived server; run
  `background=true` + `notify_on_complete`. The >500 kB chunk warning is expected, not an error.
- `node_modules/.bin/vitest run` → `Test Files N passed (N) / Tests M passed (M)`, exit 0.
- `node_modules/.bin/eslint <changed-files>` → note 4 PRE-EXISTING errors unrelated to token
  edits: `GoogleDataContext.tsx` set-state-in-effect, `summaryTiles.tsx` and `DeviceSwap.tsx`
  `react-refresh/only-export-components` (DeviceSwap intentionally exports `checkoutDeviceForSwap`
  for its test — do not "fix" that export).
