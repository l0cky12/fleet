# GUI/Desktop App Build Prompt + SSH-only Private Repo Push

Session-proven shape for: a user wants a GUI app BUILT (not just a feature), on a
target machine you cannot inspect directly, with optional real hardware control and
a push to a private GitHub repo. Combine `grill-me` for scoping, then emit ONE
self-contained build prompt plus a sequential push prompt.

## 1. Grilling before authoring (depends on the grill-me skill)

Lock these decisions BEFORE writing the prompt (one at a time, each with a recommendation):

- **Control model** — real vs mock vs hybrid. For display/settings-style GUIs the
  sweet spot is *hybrid*: real where cheap (brightness, theme via gsettings/GTK CSS),
  mocked where risky (resolution/orientation changes must NEVER touch the live
  session — xrandr/wlr-randr).
- **Stack** — for a faithful clone of a native app on Linux/Aarch, GTK4 + PyGObject
  (python-gobject, gtk4) is native and Arch-clean; HTML/CSS frontends are better for
  pixel-exact clones but need an Electron/Tauri shell.
- **Target desktop/session** — determines the REAL-control wiring: Hyprland → 
  `brightnessctl`/sysfs backlight + GTK dark preference; GNOME → D-Bus Power; KDE →
  `kscreen-doctor`. Auto-detect and gracefully degrade if unsupported.
- **Scope** — full faithful clone (sidebar nav + sub-pages + arrangement tiles) vs
  core controls only.
- **Packaging** — standalone dir (recommend) vs .desktop launcher vs PKGBUILD.

Environment-research the target facts where possible; when the target box is
unreachable (e.g. the Hermes container), probe your own box to confirm what is NOT
present so you never fabricate a validated environment. State the gap as an assumption.

## 2. Build prompt structure (token-efficient)

Keep every file small and unambiguously scoped. Behavior Contract style:

- Top: app name, stack, target OS/session.
- File tree.
- **BEHAVIOR CONTRACT** numbered list mapping each control to its handler and
  mock-vs-live mode. Explicitly forbid touching the live session for mocked controls.
  Force a footer mode indicator ("live" vs "Preview only") when a control degrades.
- Explicitly say `do not create a public repo` / admin authorization up front.
- VALIDATE section: walk each widget callback signature (value-changed / notify::active
  / changed), confirm the control module detect-gate, confirm CSS is wired. End with
  "No fabrication: if a dep is missing locally, say so rather than claim it works."

## 3. SSH-only private repo push (no gh CLI)

When the user wants GitHub push but NO `gh`, enforce privacy by construction:

- The repo must be **pre-created privately on GitHub** before the agent runs;
  the push prompt uses `git remote add origin git@github.com:<owner>/<repo>.git`
  then `git push -u origin main`.
- On "repository not found", STOP and tell the human to create the empty private
  repo — never create via gh, never `--public`.
- .gitignore for GUI apps: `__pycache__/`, `*.pyc`, `.venv/`.
- Verify: `git remote -v` + `git ls-remote origin` lists `refs/heads/main`.
- If local SSH auth fails (key absent), report the exact error; do NOT silently
  fall back to HTTPS (that would route around the user's auth choice).

## Pitfalls

- Defaulting a GUI build to "real control" risks changing the user's live display
  session — require explicit approval, lean mock-first.
- Claiming the app works when GTK4/PyGObject isn't installed on the target box.
  Build prompts must degrade gracefully and report missing deps honestly.
- Assuming `gh` is installed/auth'd when the user prefers SSH-only.
- The build prompt and the push prompt must be SEQUENTIAL (push needs the files),
  but can live in ONE combined fenced block with build running first.