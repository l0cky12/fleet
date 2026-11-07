# System-Setup Script Prompts (infra/OS provisioning)

Session-proven shape for prompts that ask a coding agent to build an OS-level setup script (Arch Linux package install + security hardening + dotfiles deploy). Distinct from app-feature prompts: the deliverable is a state-changing script, not application code.

## Grill first, then one canonical prompt

Run the grill-me interview (one question at a time, each with a recommendation) over the full decision tree BEFORE writing anything:

1. Target system + rerun behavior (fresh install vs existing → idempotent, both)
2. Dotfiles source (reference by clone URL, never local filesystem path — the prompt is self-contained and the agent discovers repo content during its read-only phase), clone location, deploy method (Stow packages, conflict backup)
3. AUR helper (bootstrap it in-script if missing; never run helper as root)
4. Privilege escalation (doas alongside sudo, never remove sudo — yay needs it)
5. Service exposure (sshd: install + harden config but leave DISABLED; enable-later pattern)
6. Firewall/jail profile tuned to machine role (desktop: deny incoming, only needed ports)
7. Per-app install method table (AUR vs npm vs repo; no flatpak per user preference)
8. Login shell change (chsh, idempotent)

Lock each decision explicitly ('Locked: ...') before moving on. End with a full spec summary and get explicit 'yes build it' before writing the prompt.

## Prompt structure for setup scripts

- Deliverable: single script; behavior contract first (idempotent, set -euo pipefail, INFO/WARN/SKIP/ERROR logging, check-before-act, never break existing configs)
- Ordered numbered steps: preflight → base → AUR helper → packages (grouped: dotfiles deps / security / network tools / VM stack / apps) → service config → security config (UFW rules, fail2ban jail values, SSH hardening with lockout guard: only disable password auth if authorized_keys non-empty) → dotfiles clone/pull + backup conflicts + stow → shell → final summary with next-steps block
- Explicit constraints section: no hardcoded paths beyond standard ones, guarded config writes, normal-user runnable with sudo escalation, bash -n + shellcheck validation with ACTUAL output as evidence
- Explicit out-of-scope section (things the agent must NOT do: remove sudo, enable services, edit dotfile content — repo is source of truth)
- Tell the agent to verify AUR package names exist during discovery and swap to canonical names if changed
- Lockout guards are mandatory: any step that could lock the user out (ssh password auth off, firewall enable) must check for keys/rule sanity first and WARN+skip otherwise

## Delivery

Print the prompt in chat as one fenced block — never a file (user preference, corrected directly). Reference dotfiles repos by their clone URL in the prompt body, never by local filesystem path — the agent discovers repo content during its read-only phase. Remind the user to review the script before running it since it makes firewall/service changes — matches their read-only-first, approval-before-state-change standing rule.

## Example: Arch workstation setup

2026-09-01 session (grill → spec → prompt). Locked decisions: idempotent both fresh+existing; dotfiles github.com/fhlkfds/dotfiles → ~/dotfiles, stow all packages with conflict backup to ~/dotfiles-backup-<date>; yay bootstrapped via clone+makepkg; opendoas + minimal doas.conf alongside untouched sudo; sshd hardened (PasswordAuthentication no, PermitRootLogin no) but disabled; UFW deny-in/allow-out + 22/tcp + 53317 udp/tcp (LocalSend); fail2ban sshd-only jail 1h/10m/5; apps all AUR (helium-browser-bin, obsidian-bin, spotify, localsend) no flatpak; claude/codex/hermes via npm -g; virt stack qemu-full+libvirt+virt-manager+dnsmasq with libvirtd enabled and libvirt group; chsh zsh with oh-my-zsh path warning.
