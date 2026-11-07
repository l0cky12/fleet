# NOMMA IT App — Design-Vibes Mockups (`.design-vibes/`)

Static HTML design mockups the user iterates on BEFORE touching the React client. They
live in `/home/liam/Projects/nomma-it-app/.design-vibes/` and are NOT part of the Vite
build (the dot-folder is never imported). Editing them does not affect `src/` or the
deploy; the repo's `npm run lint/build/test` do NOT exercise these files — do not chase
a green build as "proof" for mockup edits; the real proof is the rendered PNG + copy +
palette checks below.

## Layout — 4 vibes, each self-contained
Each vibe subfolder contains: `landing.html`, `login.html`, `nomma-logo.jpg` (the NOMMA
crest, copied from `public/nomma-logo.jpg`), and 4 rendered PNGs
(`landing-light|dark.png`, `login-light|dark.png`).

| Vibe | Atmosphere |
|------|-----------|
| `vibe1-classic-heritage` | navy/gold formal |
| `vibe2-modern-flagship` | dark-first premium |
| `vibe3-clean-parade` | light/airy minimal |
| `vibe4-bold-loud` | scarlet-dominant |

Every HTML is fully self-contained: inline CSS, `data-theme="dark"|"light"` on the
`<html>` element driving `html[data-theme=...]` variable blocks, Google Fonts (Inter body
+ Space Grotesk display). Each page exposes both themes via the `data-theme` attribute.

## Palette discipline (HARD)
School palette = **USMC scarlet + gold** with navy/off-white/charcoal neutrals. Scarlet
variants `#B22234` / `#CE1126` / `#E01830` / `#C62638` and deeper `#A00F22`/`#8F0F1F`;
golds `#C9A227` / `#F2C14E` / `#FFC72C` / `#E3C35B` / `#E4B32B`; navy `#0B1D3A` / `#12244A` /
`#1B2F55` / `#071228`; off-whites/cream `#F7F5F0` / `#FBFAF6` / `#FCFBF7` / `#FFF6ED`.
**NEVER** use indigo/violet/fuchsia/emerald/teal. Note: the Google "G" in the
"Sign in with Google" SVG legitimately contains `#4285F4`/`#34A853`/`#FBBC05`/`#EA4335`
(Green + Blue) — these are the Google logo brand mark, NOT the app palette; don't flag them.

## Copy rules (HARD) — this is an internal IT tool, NOT a military/recruiting page
The user explicitly rejected military theming. **Forbidden**: `Semper Fidelis`, `Always
Faithful`, `JROTC`, `Marine`, `take command`, `fleet`, `command console`, `stand at
attention`, `sound off`, `Sir`/`Ma'am`, `unit`, `motto`, `mission(-ready)`, `secure
console`, `Energy One`. The `unit` word also appears as a CSS class name
(`.brand .unit`) — rename it (e.g. `.org`) so a word-boundary grep stays clean.
Appropriate voice: "NOMMA IT" wordmark, "Internal IT management platform" tag, bullets
"Asset inventory / Guided workflows / Complete audit trail", login "Sign in to NOMMA IT",
footer "Authorized personnel only · All activity is logged".

### Verify copy with word boundaries (grep substring false-positives!)
`grep -rniE '\b(semper fidelis|faithful|jrotc|marine|command|fleet|sound off|sir|ma'am|unit|motto|mission|ready)\b'`
The MUST be word-boundary: e.g. `unit` appears as a substring inside "comm**unit**y" —
a naive `grep unit` flags every "community" even though it's not military. Use `\b`.

## Playwright render recipe
Playwright is NOT importable from system python (`PEP 668`). Install it in a throwaway
venv (browsers already downloaded, so no `playwright install` needed):
```bash
python3 -m venv /tmp/pwenv && /tmp/pwenv/bin/pip install --quiet playwright
```
Point Playwright at the system chromium via `executable_path` (NOT the default browser
download). Known-good binary (ms-playwright cache):
`/home/liam/.hermes/profiles/orchestrator/home/.cache/ms-playwright/chromium-1234/chrome-linux64/chrome`
Script to run: `scripts/render_vibes.py` (adjust `BASE`/`CHROME` if paths drift).
- Viewport `1440x900`, `device_scale_factor=1`.
- `page.goto("file://...")` with `wait_until="networkidle"`, then set
  `document.documentElement.setAttribute('data-theme', theme)` and screenshot LIGHT then DARK.
- Use `launch(args=["--no-sandbox"])`.

## Post-render verification
- Every PNG exists and > 20 KB: `find . -name '*.png' -size -20k` must return nothing.
- Visual spot-check a couple with `vision_analyze` to confirm not-blank + correct copy
  (blind file-size checks won't catch an all-black/all-white render).
