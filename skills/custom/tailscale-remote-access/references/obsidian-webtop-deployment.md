# Liam's deployed obsidian-webtop (NOMMA / homelab)

Session-derived deployment facts (Aug 2026). Use these when working on Obsidian remote access.

## The container

- Name: `obsidian-webtop` — image `obsidian-webtop:latest`, compose at `/home/liam/Resource/docker-container/webtop/docker-compose.yml`
- **ALWAYS-ON: never stop / restart / delete this container.** Liam's standing rule — refused without explicit approval. Changing its password or compose requires a restart, so flag and ask rather than act.
- Image: custom linuxserver/webtop build with Obsidian pre-installed (Dockerfile in same folder).

## Ports (published)

| Host port | In-container | Purpose |
|-----------|-------------|---------|
| 6901 | 3001 | HTTPS web desktop (also exposed publicly on LAN) |
| 3001 | 3001 | HTTPS web desktop |
| 3000 | (unpublished) | README claims HTTP, but compose only publishes 3001/6901 — HTTP 3000 is NOT reachable |

## Vault mount

- Host `/home/liam/My Vault` → container `/config/Obsidian/Vaults/My Vault`
- The vault is a git repo (`AGENTS.md` present) — safe to iterate.

## Login

- Basic auth user `obsidian` from `CUSTOM_USER`; password default `changeme` (from `PASSWORD`).
- HTTPS login screen returns HTTP **401** when probed with curl — that is the healthy auth gate, NOT a failure.

## Access URLs

- Local/LAN: `https://10.2.1.136:3001` (host `10.2.1.136` on homelab `10.2.1.0/24`)
- Remote (intended): Tailscale — `https://<tailnet-ip>:3001` or MagicDNS name.

## Environment

- Host: Debian 13 LXC (Proxmox), NO `/dev/net/tun` → Tailscale must use `--tun=userspace-networking`.
- Other containers on this host: hermes-workspace (3002), finance-dashboard (8081), nomma-it-app, calorie-tracker (8082), hermes-control (8080), etc.

## Tailscale commands delivered to Liam (he runs them himself)

```bash
curl -fsSL https://tailscale.com/install.sh | sh
tailscale version
sudo tailscaled --tun=userspace-networking &
sudo tailscale up --authkey=YOUR_KEY --advertise-tags=tag:servers --hostname=hermes-obsidian
tailscale status
tailscale ip -4
```

## Security caveat

- This container is a full GUI desktop with passwordless sudo and vault access — never expose it to the public internet or a Cloudflare Tunnel. Tailscale is the correct isolation.