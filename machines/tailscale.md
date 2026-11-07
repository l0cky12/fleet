# tailscale (subnet router)

The Tailscale app running on TrueNAS. It is the subnet router and exit node that lets the tailnet reach both LANs.

## Tailscale

| Field | Value |
|---|---|
| MagicDNS | `tailscale.tail36fb9.ts.net` |
| Tailscale IP | 100.67.121.61 |
| OS | Linux, Alpine 3.22.5 (TrueNAS app container) |
| Client | 1.102.3 (update available) |
| Key expiry | disabled |
| Routes advertised and approved | 10.2.1.0/24, 192.168.1.0/24, 0.0.0.0/0, ::/0 (exit node) |

## Notes

- A fresh redeploy of the TrueNAS app joins with no routes. Set **Advertise routes** in the app form, then redeploy.
- When LAN ping is broken, check in this order. The router advertises the route. The route is approved in the admin console. The client runs with `--accept-routes`. The target routes replies back.
- SSH as `liam` refused hermes's keys on 2026-11-07.
