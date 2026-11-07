---
name: docker-obsidian-web-desktop
title: Docker Obsidian Web Desktop
description: Deploy Obsidian as a browser-accessible desktop application via Docker using kasmweb/obsidian or linuxserver/webtop
---

# Deploying Obsidian as a Web-Accessible Desktop in Docker

Use this skill when asked to set up Obsidian access via a web browser, or research Docker-based solutions for running Obsidian remotely.

## Best Option: kasmweb/obsidian (Pre-built, Official)

The `kasmweb/obsidian` image is the official Kasm Workspaces image with Obsidian pre-installed. It runs a full XFCE desktop via KasmVNC that streams to any browser.

**Image:** `kasmweb/obsidian:1.19.0` (stable, ~1.1 GB multi-arch)
**Port:** 6901 (HTTPS)
**User:** `kasm_user` (UID 1000) — matches typical host UID 1000
**Password:** Set via `VNC_PW` env var (default from Docker Hub: `password`)

### Docker Compose

```yaml
services:
  obsidian:
    image: kasmweb/obsidian:1.19.0
    container_name: obsidian
    restart: unless-stopped
    ports:
      - "6901:6901"
    environment:
      - VNC_PW=changeme
    volumes:
      - /home/liam/My Vault:/home/kasm-user/My Vault
    shm_size: "512m"
```

### Docker Run

```bash
docker run -d \
  --name obsidian \
  --restart unless-stopped \
  -p 6901:6901 \
  -e VNC_PW=changeme \
  -v "/home/liam/My Vault:/home/kasm-user/My Vault" \
  --shm-size=512m \
  kasmweb/obsidian:1.19.0
```

### Access

- URL: `https://YOUR_HOST:6901`
- User: `kasm_user`
- Password: from `VNC_PW`
- Inside Obsidian: Open folder as vault → `/home/kasm-user/My Vault`

## Alternative: linuxserver/webtop (DIY, More Flexible)

Use when user needs multiple apps in one desktop, or prefers the linuxserver ecosystem.

**Image:** `lscr.io/linuxserver/webtop:ubuntu-mate` (or `debian-xfce`, `alpine-mate`, etc.)
**Ports:** 3000 (HTTP), 3001 (HTTPS)
**Environment:** `PUID=1000`, `PGID=1000`, `TZ=Etc/UTC`

### Docker Compose

```yaml
services:
  webtop:
    image: lscr.io/linuxserver/webtop:ubuntu-mate
    container_name: webtop
    environment:
      - PUID=1000
      - PGID=1000
      - TZ=Etc/UTC
    volumes:
      - /home/liam/My Vault:/config/My Vault
      - ./webtop-config:/config
    ports:
      - 3000:3000
      - 3001:3001
    shm_size: "1gb"
    restart: unless-stopped
```

### Installing Obsidian Inside webtop

```bash
docker exec -it webtop bash
curl -s https://api.github.com/repos/obsidianmd/obsidian-releases/releases/latest \
  | grep browser_download_url | grep AppImage | grep -v arm64 | head -1 \
  | cut -d '"' -f 4 | wget -qi - -O /tmp/obsidian.AppImage
chmod +x /tmp/obsidian.AppImage
/tmp/obsidian.AppImage --appimage-extract -o /opt/obsidian
ln -s /opt/obsidian/AppRun /usr/local/bin/obsidian
```

## Key Parameters

| Parameter | kasmweb/obsidian | linuxserver/webtop |
|-----------|-----------------|-------------------|
| Port | 6901 (HTTPS only) | 3000 (HTTP), 3001 (HTTPS) |
| shm_size | 512m minimum | 1gb recommended |
| UID mapping | Fixed at 1000 | Configurable via PUID |
| GPU acceleration | /dev/dri passthrough | DRINODE/DRI_NODE env vars |
| Wayland | No (XFCE) | Yes (most tags) |

## Performance

- **shm-size:** Critical for KasmVNC — minimum 512m, 1gb recommended
- **RAM:** 1-2 GB for the container
- **GPU:** Optional but recommended for smoother experience. Passthrough `/dev/dri` for Intel/AMD.
- **Network:** Wired preferred. KasmVNC uses adaptive compression.

## Security

> ⚠️ Container provides passwordless sudo via browser GUI. Do NOT expose to the internet without a reverse proxy and strong authentication.

1. Always change `VNC_PW` from default
2. Use VPN/SSH tunnel or reverse proxy (SWAG, Cloudflare Tunnel, nginx) for internet access
3. Self-signed certificate is expected — accept the browser warning
4. For `seccomp=unconfined`: Only use on older kernels where desktop apps crash without it

## Image Tags

### kasmweb/obsidian tags
- `1.19.0` — Latest stable (multi-arch: ~1129MB)
- `1.18.0` — Previous stable (~1107MB)
- `1.19.0-rolling-daily` — Nightly rebuilds with latest Obsidian
- `1.19.0-rolling-weekly` — Weekly rebuilds
- `develop` — Bleeding edge
- `x86_64-*` / `aarch64-*` — Architecture-specific tags

### linuxserver/webtop tags
- `latest` — XFCE Alpine (default)
- `ubuntu-mate` — Ubuntu MATE (good for compatibility)
- `debian-xfce` — Debian XFCE (stable)
- `alpine-mate` — Lightweight Alpine
- `fedora-kde`, `ubuntu-kde`, `ubuntu-i3`, etc.

## Verification

1. `docker compose up -d` starts the container
2. `docker logs obsidian` should show KasmVNC startup messages
3. Browser at `https://HOST:6901` shows login prompt
4. Log in with kasm_user / password
5. Obsidian should auto-launch (kasmweb) or be launchable from desktop menu (webtop)
6. Vault at `/home/kasm-user/My Vault` should show all files