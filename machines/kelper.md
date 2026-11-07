# kelper

An Arch Linux machine on the 192.168.1.0/24 LAN, the second network that the `tailscale` router node bridges. Joined the tailnet on 2026-09-10.

## Tailscale

| Field | Value |
|---|---|
| MagicDNS | `kelper.tail36fb9.ts.net` |
| Tailscale IP | 100.71.65.102 |
| OS | Linux, Arch Linux |
| Client | 1.104.4 (update available) |
| Key expires | 2027-03-09 |
| Connection from hermes | direct, LAN endpoint 192.168.1.168 |

## Hardware and OS

Not collected yet. On 2026-11-07, `ssh liam@kelper` refused hermes's keys (publickey/password only). Run this on kelper and paste the output here:

```bash
bash scripts/host-facts.sh
```

## Role

To fill in: what kelper is for, and which agents run on it.
