# hubble

A Debian 13 Linux machine on the 10.2.1.0/24 LAN, the same network as hermes. Joined the tailnet on 2026-10-22.

## Tailscale

| Field | Value |
|---|---|
| MagicDNS | `hubble.tail36fb9.ts.net` |
| Tailscale IP | 100.119.13.105 |
| OS | Linux, Debian 13.7 (trixie) |
| Client | 1.104.2 (update available) |
| Key expires | 2027-04-20 |
| Connection from hermes | direct, LAN endpoint 10.2.1.121 |

## Hardware and OS

Not collected yet. On 2026-11-07, `ssh liam@hubble` refused hermes's keys (publickey/password only). To fill this in, run this on hubble and paste the output here:

```bash
bash scripts/host-facts.sh
```

Or install hermes's key once (`ssh-copy-id liam@hubble`) and run `ssh hubble 'bash -s' < scripts/host-facts.sh` from hermes.

## Role

To fill in: what hubble is for, and which agents run on it.
