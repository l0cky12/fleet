# Omakub-to-Dotfiles Research Session (2026-09-05)

## Context

User wanted prompts to add three Omakub/Omarchy features to their Arch Linux Hyprland dotfiles (Stow-managed, with `bindd` syntax, a `$scriptsDir` convention, and strict AGENTS.md rules). The prompts needed to be grounded in Omakub's actual implementation — not just video behavior.

## Research Sources Used

| Feature | Source | Key findings |
|---|---|---|
| Gaps toggle (Super+Shift+Backspace) | `basecamp/omarchy` at `bin/omarchy-hyprland-window-gaps-toggle` + PR #3843 | Initial version hardcoded 10/5/2 gaps. PR #3843 fixed it to read from `hyprctl getoption general:gaps_out -j` dynamically. |
| Toggles menu (Super+Ctrl+O) | `omarchy.org/manual/toggles-idle-screensaver/` + `manual/13-toggles-idle-screensaver.md` | Flag files at `~/.local/state/omarchy/toggles/`, named for the *off* state. Individual hotkeys per toggle. CLI: `omarchy toggle <name>`. |
| Btop + toggle float (Super+Ctrl+T, Super+T) | `manual/04-navigation.md` + `manual/07-hotkeys.md` + `default/hypr/bindings/tiling-v2.lua` | Super+Ctrl+T opens btop floating. Super+T = `togglefloating` dispatcher. Theme picker was on Super+T in target — conflict needed resolution. |

## Key Reverse-Engineering Techniques Used

1. **Search `site:github.com/basecamp/omarchy <feature>`** — got straight to the relevant source files and PRs.
2. **Read the official manual pages** — the Omakub manual at `omarchy.org/manual/` documents every hotkey and toggle with its exact behavior.
3. **Read PR discussions** — PR #3843 revealed that the initial gaps toggle had a bug (hardcoded values) and the fix was to read from live `hyprctl getoption`.
4. **Cross-reference the source with the video** — the NetworkChuck video showed the behavior; the source revealed how it actually worked under the hood.

## Adaptation Mapping

| Omakub concept | Target dotfiles mapping |
|---|---|
| `SUPER + SHIFT + BACKSPACE` (Lua) | `$mainMod SHIFT, Backspace` (bindd syntax) |
| `omarchy-hyprland-window-gaps-toggle` script | `hypr/.config/hypr/scripts/toggle-gaps.sh` |
| Script variable: implicit in PATH | Script variable: `$scriptsDir` (set in var.conf) |
| Flag files at `~/.local/state/omarchy/toggles/` | Flag files at `~/.local/state/toggles/` |
| `omarchy toggle <name>` CLI | `~/.local/bin/toggle <name>` CLI |
| `omarchy toggle idle` (Super+Ctrl+I) | Already had `desktop-mode toggle stay-awake` on Super+Shift+I — reuse existing infra |
| Rofi detection not needed (shell is fixed) | Used existing `pick()` pattern from `power-menu.sh` (rofi → fuzzel → wofi → bemenu fallback) |
| Live reload: built-in | Constraint: no reload, show git diff only |

## Conflict Resolution

The target already had `Super+T` bound to the theme picker (`quickshell ipc call theme toggle`). Omakub uses `Super+T` for `togglefloating`. Resolution: keep both functions — move the theme picker's sole `Super+T` binding replacement to `togglefloating`, since the theme picker is also on `Super+Ctrl+Shift+Space`.

## Key Pitfall Avoided

If only the *initial* gaps toggle source had been read (the hardcoded 10/5/2 version), the prompt would have implemented a feature that breaks when the user has non-default gap settings. Reading PR #3843 revealed the dynamic-read fix.

## Prompt Structure Used for Each Feature

1. **Reference source** — "Based on Omakub source at `bin/omarchy-hyprland-window-gaps-toggle` and PR #3843"
2. **What it does** — exact behavior description
3. **How Omakub implements it** — the core logic
4. **Implementation instructions** — target-specific paths, syntax, script structure
5. **Rules** — Stow paths, no reload, git diff only