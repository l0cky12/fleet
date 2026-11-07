# tycho (laptop, unconfirmed)

An Arch Linux machine that runs the Hermes desktop app and connects to the gateway on hermes. This page assumes tycho is your laptop. It is the only Linux node that goes offline, and it is where the desktop client runs. Confirm, and rename the heading if that's wrong.

## Tailscale

| Field | Value |
|---|---|
| MagicDNS | `tycho.tail36fb9.ts.net` |
| Tailscale IP | 100.77.181.106 |
| OS | Linux, Arch Linux |
| Client | 1.104.4 (update available) |
| Key expires | 2027-03-24 |
| Last seen | 2026-11-06 21:37 UTC (offline on 2026-11-07) |
| Accept routes | on (verified 2026-09-29 by pinging 10.2.1.177 through the subnet router) |

## Hardware and OS

Not collected yet. tycho was offline on 2026-11-07. When it's back, run:

```bash
bash scripts/host-facts.sh
```

## Role

- Runs the Hermes desktop app. Its config is `~/.config/hermes-desktop/config.json` on tycho, not on hermes.
- The app reaches the hermes dashboard through an SSH tunnel to hermes port 9121.
