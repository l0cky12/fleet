# NOMMA IT App — Bold Brand Overhaul (indigo→violet→fuchsia)

The client `src/**` was given a BOLD, colorful brand overhaul, superseding the earlier
conservative navy/gold "polish" described in `client-design-system.md` (that file documents the
older palette — treat THIS as the current identity). 11 files changed, all green: `tsc -b` exit 0,
`vite build` exit 0, `vitest run` 176 passed. This reference is additive + non-destructive so it can
coexist with the older design-system reference.

## Current brand identity
- **Signature gradient** `--gradient-brand`: `linear-gradient(135deg,#6366f1 0%,#8b5cf6 48%,#d946ef 100%)`
  (indigo-500 → violet-600 → fuchsia-500).
- Deep (login hero / brand panel): `linear-gradient(135deg,#4338ca,#7c3aed,#c026d3)`.
- Soft tint (icon chips / empty-state badge): `#eef2ff → #faf5ff → #fdf2f8` (`bg-gradient-brand-soft`).
- Solid primary under the gradient: indigo-600 `#4f46e5` / hover indigo-700; dark primary indigo-400 `#818cf8`.
- Light surface tinted `#f5f6ff`; dark surfaces = deep violet night `#131226` / `#181632`.
- Headings use `--font-display` (Space Grotesk); body Inter. Red `#e11d48` reserved for destructive only.

## How it went bold in ONE rule (the key technique)
`src/index.css` `@layer utilities` overlays `background-image: var(--gradient-brand)` onto the exact
class `.bg-interactive`, so every primary button / active segment pill / avatar badge / step
indicator (~100 uses) became the gradient automatically. Because `background-image` paints above
`background-color`, the solid `--interactive-primary` stays underneath — so `text-interactive`,
`ring-interactive`, and `bg-interactive/10` opacity variants keep resolving as tints. Add
`.bg-interactive:hover { filter: brightness(1.06); }` for reactive hover (the gradient image covers any
hover COLOR change, so use brightness/shadow, not `hover:bg-interactive-hover`, for feedback).
Full worked recipe + gradient-spinner mask: the `frontend-ui-refresh` skill's
`references/bold-brand-gradient-overlay.md`.

## Files changed (11)
`src/index.css`, `src/layouts/AppLayout.tsx`, `src/pages/LoginPage.tsx`, `src/pages/LandingPage.tsx`,
`src/components/{PageHeader, EmptyState, WorkflowTile, DashboardTile, WorkflowShell, Spinner,
ThemeToggle}.tsx`.

## Where bold signal landed
- **AppLayout**: 1.5px full-width gradient sidebar stripe; active nav = `bg-gradient-brand text-white
  shadow-glow` pill + white indicator bar; brand wordmark uses `text-gradient`; logo violet-ring.
- **LoginPage**: brand panel `from-indigo-700 via-violet-700 to-fuchsia-600` hero + cyan/fuchsia/
  violet glow orbs, dot pattern, gradient highlight chips.
- **PageHeader**: vertical 1.5×7 gradient accent bar beside the title.
- **WorkflowTile / DashboardTile**: top bar `h-1 bg-gradient-to-r from-indigo-500 via-violet-500
  to-fuchsia-500`; icon chips `bg-gradient-brand-soft` → hover `bg-gradient-brand text-white shadow-glow`.
- **EmptyState / WorkflowShell**: icon chips `bg-gradient-brand-soft ring-interactive/15`.
- **ThemeToggle**: active = `bg-gradient-brand text-white shadow-glow`.

## Test-safety notes
Tests (NommaInterface.test.tsx, WorkflowsPage, DeviceSwap.test.tsx, newStaffOnboarding.test.ts) assert
rendered text, aria-labels, `md:hidden`, and `>Logs</a>` boundaries — NOT classes. Keep asserted
labels as direct text children and preserve aria-labels; only visual classes changed here. All 176
tests stayed green.

## Verify with bins only
`node_modules/.bin/tsc -b` exit 0; `node_modules/.bin/vite build` exit 0 (run
`background=true` + `notify_on_complete`; >500 kB chunk warning expected); `node_modules/.bin/vitest
run` → `Test Files 21 passed (21) / Tests 176 passed (176)`. `npm run` is profile-pinned → do NOT use it.
