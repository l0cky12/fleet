---
name: debian13-lxc-ctf-builds
description: Use when building Debian 13 LXC lab servers (sshd/pct).
---

# Debian 13 LXC lab builds (pct)

## sshd port change: disable ssh.socket first
Debian 13 runs sshd via systemd **socket activation** (`ssh.socket`), which listens on port 22 and ignores `Port` in sshd_config. After editing the port:

```bash
systemctl disable --now ssh.socket
systemctl enable ssh.service
systemctl restart ssh.service
```

Symptom if skipped: `ss -tln` shows port 22, sshd_config shows the right port, `sshd -t` clean.

## Port sed must be end-anchored
Never `sed 's/^Port 22/Port 2220/'` — it re-matches the prefix of the already-rewritten `Port 2220` and yields `Port 222020`. Use `sed -E 's/^#?Port [0-9]+$/Port 2220/'` (idempotent).

## Dashed filenames: every command needs ./
`chown user:group "-file07"` parses the filename as an option and fails (fatal under `set -e`). Prefix `./` on chown/chmod/cp/cat for files named `-...`.

## Root-created dirs keep root ownership
`useradd -m` runs before artifacts are created by root; any dir root creates inside a user's home stays root-owned. Explicitly `chown <user>:<user>` it — players need their own home subdirs to be theirs.

## Idempotency for generated passwords
Read pass files into a map and reuse; generate only when missing so re-runs never rotate passwords.
