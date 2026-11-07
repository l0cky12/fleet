# Binary-Based MCP Server Deployment Across Profiles

How to install a native/binary MCP server (e.g. codebase-memory-mcp) and make it available to **specific Hermes profiles only**.

## Problem

- Hermes profiles each have their own sandboxed `$HOME` (`/home/liam/.hermes/profiles/<name>/home/`)
- Running `install.sh` from the orchestrator session drops the binary into the **orchestrator's sandbox** — not a shared/system-wide location
- Profiles need a shared binary path and per-profile `mcp_servers` config in their own `config.yaml`
- Some profiles already have MCP servers configured (code-reviewer); some have `_mcp_servers: {}` (devops-engineer opt-out); most have none at all

## Workflow

### 1. Install the binary to a shared location

Don't rely on the installer's auto-detected `$HOME/.local/bin/` — it will go to the profile sandbox. Instead:

```bash
# Let installer run first (targets sandboxed home)
curl -fsSL https://.../install.sh | bash -s -- --skip-config

# Copy to system-wide shared location
cp /home/liam/.hermes/profiles/orchestrator/home/.local/bin/<binary> /home/liam/.local/bin/<binary>
chmod +x /home/liam/.local/bin/<binary>
```

Or skip the installer entirely and download the release archive directly to `~/.local/bin/`.

### 2. Add per-profile MCP config

Each target profile needs its own `mcp_servers` entry in `<profile-home>/config.yaml`:

```yaml
mcp_servers:
  codebase-memory:
    command: "/home/liam/.local/bin/codebase-memory-mcp"
    timeout: 120
```

### 3. Profile-specific considerations

| Profile state | Action |
|---|---|
| No `mcp_servers` key at all | Append the full block before the next top-level key |
| Has `_mcp_servers: {}` (underscore-prefixed, empty) | Replace `_mcp_servers: {}` with the real `mcp_servers` block — the underscore-prefixed variant is a no-op marker that explicitly disables MCP |
| Has existing `mcp_servers` with other servers | Insert the new server as the first entry in the existing `mcp_servers` dict |

### 4. Verify

```bash
for profile in name1 name2 name3; do
  echo "=== $profile ==="
  grep -A3 "codebase-memory" /home/liam/.hermes/profiles/$profile/config.yaml
done
```

## Pitfalls

- **The `_mcp_servers: {}` marker** — this explicitly disables MCP. Replace it, don't append alongside it.
- **Sandboxed PATH** — profiles run with a sandboxed `$HOME` so `~/.local/bin/<binary>` inside the profile shell won't resolve to the real path. Always use the **absolute real path** in the `command` field.
- **Restart required** — Hermes discovers MCP servers at session start. The profile must be fully restarted for the server to appear.
- **`mcp` Python package** — already installed in the Hermes agent venv (`/home/liam/.hermes/hermes-agent/venv/`); no user action needed.
- **Only stdio transport** — native MCP servers configured via `command` + `args` use stdio transport. For HTTP servers, use the `url` field instead.