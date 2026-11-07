# Machines

Every device on the `tail36fb9.ts.net` tailnet. [`tailnet.md`](tailnet.md) is the generated live table with IPs, versions, and key expiry. The pages below hold what the API can't tell you.

| Machine | What it is | Page |
|---|---|---|
| hermes | Proxmox LXC on the 10.2.1.0/24 LAN. Runs Hermes Agent, Claude Code, Codex, Grok, T3 Code. Source of the custom skills. | [hermes.md](hermes.md) |
| hubble | Debian 13 box on the 10.2.1.0/24 LAN | [hubble.md](hubble.md) |
| kelper | Arch Linux box on the 192.168.1.0/24 LAN | [kelper.md](kelper.md) |
| p-5960-3999 | "The 3999", a Windows machine | [p-5960-3999.md](p-5960-3999.md) |
| tycho | Arch Linux, runs the Hermes desktop app. Assumed to be the laptop. | [tycho.md](tycho.md) |
| tailscale | TrueNAS Tailscale app. Subnet router for both LANs and the exit node. | [tailscale.md](tailscale.md) |
| wazuh | Wazuh SIEM server | [wazuh.md](wazuh.md) |
| iphone-15-plus-1 | iPhone. Its device hostname reports as `localhost`. | (table only) |

## Tailnet facts

- Owner: one personal account. All devices belong to it, and none are tagged.
- ACL: wide open (`src * -> dst *`). The policy file still has stale entries for deleted hosts.
- Tailscale SSH is off on every node, so hermes reaches other machines through plain SSH keys.
- Every node has a client update available as of 2026-11-07.
- The admin API key on hermes (`~/.config/tailscale/api-key`) expires on 2026-12-28. `scripts/tailnet-snapshot.py` needs it, and falls back to `tailscale status` without it.

## Adding a machine

1. Join it to the tailnet.
2. Clone this repo and run `bash scripts/host-facts.sh` (or `scripts\host-facts.ps1` on Windows).
3. Create `machines/<host>.md` from the output, using `hubble.md` as the template.
4. Run `python3 scripts/install-skills.py --plugins` to deploy skills.
5. From hermes, run `python3 scripts/tailnet-snapshot.py` and commit.
