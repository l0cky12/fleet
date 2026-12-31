# galileo

A Linux machine on the 10.2.1.0/24 LAN, the same network as hermes. Joined the tailnet on 2026-12-31.

## Tailscale

| Field | Value |
|---|---|
| MagicDNS | `galileo.tail36fb9.ts.net` |
| Tailscale IP | 100.79.26.107 |
| OS | Linux (distribution not collected yet) |
| Key expires | 2027-06-29 |
| Connection from hermes | direct, LAN endpoint 10.2.1.247 |

## Hardware and OS

Not collected yet. On 2026-12-31, `ssh liam@100.79.26.107` from hermes was refused: none of hermes's keys are authorized there. To fill this in, run this on galileo and paste the output here:

```bash
bash scripts/host-facts.sh
```

Or install hermes's key once (`ssh-copy-id liam@galileo`) and run `ssh galileo 'bash -s' < scripts/host-facts.sh` from hermes.

## Role

To fill in: what galileo is for, and which agents run on it.
