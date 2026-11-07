# MCP Server Profile-Fit Evaluation

When the user shares a link to an MCP server and asks "set this up for the profile that will best use it," use this evaluation pattern.

## Workflow

1. **Research the MCP server.** Read the repo README or docs. Determine:
   - Transport type (stdio vs HTTP/streamable-http)
   - Tools it provides (exact names and purposes)
   - Auth requirements (API key, token, or none)
   - Whether it's self-hosted or a remote endpoint

2. **Map tools to profile responsibilities.** For each installed profile, ask: does this tool directly serve what this profile does?
   - `deep-researcher` → research tools, search engines, API discovery
   - `wiki-researcher` → knowledge-base search, source discovery
   - `orchestrator` → routing, discovery, coordination
   - `backend-developer` → API clients, dev tools, database tools
   - `devops-engineer` → infrastructure tools, cloud APIs
   - `security-engineer` → security scanning, threat intel

3. **Select the narrowest match.** The profile whose core mission most closely aligns with the MCP's tool capabilities wins. A research search engine belongs on `deep-researcher`, not on every profile.

4. **Configure via config.yaml.** For remote HTTP/streamable-http servers:
   ```yaml
   mcp_servers:
     server_name:
       url: "https://example.com/mcp"
   ```
   For stdio servers:
   ```yaml
   mcp_servers:
     server_name:
       command: "npx"  # or uvx, or a binary
       args: ["-y", "package-name"]
       env:
         API_KEY: "value"
   ```

5. **Verify.** Run `hermes -p <profile> mcp list` (or check config) to confirm the server is registered.

## Example: Not Human Search

- **Server:** `https://nothumansearch.ai/mcp` (streamable-http, no auth)
- **Tools:** `search_agents`, `get_site_details`, `get_stats`
- **Purpose:** Search engine for AI agents to find agent-ready websites, APIs, and services
- **Best profile:** `deep-researcher` — its core mission is research, and this is a research/search tool purpose-built for agents
- **Config:**
  ```yaml
  mcp_servers:
    nothumansearch:
      url: "https://nothumansearch.ai/mcp"
  ```

## Key Questions

- Does this MCP server's tools directly serve this profile's core mission?
- Is there a simpler built-in alternative that already covers the need?
- Is the server remote (no local install) or does it require managing a subprocess?
- Does the profile already have enough tools for its role, or is this a genuine capability gap?