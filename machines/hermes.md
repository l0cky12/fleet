# hermes

The agent server. Hermes Agent, Claude Code, Codex, Grok, and T3 Code all run here, and it is the source machine for every custom skill in this repo.

## Tailscale

| Field | Value |
|---|---|
| MagicDNS | `hermes.tail36fb9.ts.net` |
| Tailscale IP | 100.100.64.121 |
| Key expires | 2027-03-11 |
| Accept routes | off (`tailscale status` warns about this; the LAN is reachable directly anyway) |

## Hardware and OS

Collected with `scripts/host-facts.sh` on 2026-11-07.

| Fact | Value |
|---|---|
| Type | Proxmox LXC container, CT 117 (root disk `pve-vm--117--disk-0`) |
| OS | Debian GNU/Linux 13 (trixie), kernel 7.0.6-2-pve |
| CPU | AMD Ryzen 5 3600, 10 cores allotted |
| Memory | 31 GiB |
| Root disk | 393 GB total, 229 GB free |
| LAN | 10.2.1.136/24 on `eth0` |

## Agents and tools

| Tool | Version | Skills live in |
|---|---|---|
| Claude Code | 2.1.319 | `~/.claude/skills`, plugins `mattpocock-skills`, `frontend-design` |
| Codex | 0.167.0 | `~/.codex/skills` |
| Grok | 1.0.77 | plugin `mattpocock-skills`, and it also reads `~/.claude/skills` |
| Hermes Agent | 0.22.6 | `~/.hermes/skills` (origin of the `hermes` custom skills) |
| Antigravity (`agy`) | 1.6.7 | `~/.gemini/config/skills`. T3 Code's provider has its own profile, which reads that folder too |
| Docker | 29.9.0 | |
| Node / Python | 22.22.3 / 3.13.5 | |

## Services

| Service | Where |
|---|---|
| Hermes gateway, dashboard, studio (user systemd units `hermes-*`) | API on 127.0.0.1:8644, tailnet ports 8645, 8447-8453, 8461 |
| T3 Code (`t3code.service`) | |
| Hermes Web UI (Docker) | :8787 |
| Obsidian webtop (Docker) | :3001, :6901 |
| Spotify Trackerr (Docker) | 100.100.64.121:8448 |
| NOMMA local app + Postgres (Docker) | 100.100.64.121:3110 |
| GitHub MCP server, teamclaude (Docker) | internal |
| Ollama | 127.0.0.1:11434 |

## Notes

- The box runs at high iowait, so dashboard starts can take 13 to 80 seconds.
- Refresh this skills repo from here: `python3 scripts/collect-skills.py`.
