# Linkwarden MCP server (`linkwarden-mcp`)

Community npm package linking Hermes to a Linkwarden bookmark archive via stdio.

## Package

- **npm:** `linkwarden-mcp` (community, not official)
- **Source:** github.com/ni-c/linkwarden-mcp
- **Runtime:** Node ≥ 22

## Environment variables

| Variable | Required | Description |
|----------|----------|-------------|
| `LINKWARDEN_URL` | Yes | Instance base URL, no `/api/v1` suffix. `https://` required unless `LINKWARDEN_INSECURE_TLS` is set. |
| `LINKWARDEN_TOKEN` | Yes | Access token from Settings → Access Tokens |
| `LINKWARDEN_READ_ONLY` | No | `"true"` exposes only read tools; omit for write access |
| `LINKWARDEN_ALLOW_TOOLS` | No | `"essential"` to trim tool surface. |
| `LINKWARDEN_INSECURE_TLS` | No | `"true"` to accept self-signed certs (not recommended; prefer internal CA) |

## Config entry (Hermes `config.yaml`)

```yaml
mcp_servers:
  linkwarden:
    command: "npx"
    args: ["-y", "linkwarden-mcp"]
    env:
      LINKWARDEN_URL: "https://links.yourdomain.com"
      LINKWARDEN_TOKEN: "<token>"
      LINKWARDEN_READ_ONLY: "true"
```

If the host has Node installed off-PATH (LXC/container), see the "Stdio MCP
servers with off-PATH environments" section in the parent skill for the full
binary-path + PATH override pattern.

## Token location

Linkwarden UI → Settings → Access Tokens → New Access Token. Minimal scope is
read-only bookmarks access.

## Safety note

Token travels in plain text over `LINKWARDEN_URL`. If using http, the token is
exposed on the wire to anyone on the network segment.