# Registering an MCP server into Hermes profiles (validated workflow)

Worked, verified sequence from registering codebase-memory-mcp on the `scribe` and `forge` profiles (Aug 2026). Use this when "install/register MCP server X on profile(s)".

## Decision flow

1. Discover read-only first. Check target profile `config.yaml` `mcp_servers:` block.
2. Check whether the binary already exists (`$HERMES_HOME/profiles/<p>/home/.local/bin/<bin>`, or elsewhere) before downloading — reuse + verify beats reinstalling.
3. Confirm Hermes is a supported surface in the tool's own client matrix (many tools list `Hermes | Detected | $HERMES_HOME/config.yaml`).
4. Get explicit user approval (state-changing writes to profile config). Back up: `cp config.yaml config.yaml.bak.$(date +%Y%m%d_%H%M%S)` per profile.
5. Patch, re-read whole file, YAML-validate, MCP handshake.

## Example MCP entry (Hermes `config.yaml` `mcp_servers:`)

```yaml
mcp_servers:
  codebase-memory-mcp:
    command: /home/liam/.hermes/profiles/orchestrator/home/.local/bin/codebase-memory-mcp
    args: []
    enabled: true
```

Match the file's existing list style: scribe used `args:` then `- '-y'` (no extra indent); forge used `args:` then `      - -y` (extra indent). Two different styles appear in the wild — copy the one already in that file.

## YAML validation

```bash
python3 -c "import yaml; d=yaml.safe_load(open('<config>')); print(list(d['mcp_servers'].keys()))"
```
Expect the new key alongside existing ones.

## MCP stdio initialize handshake (proves the server starts + advertises tools)

```bash
BIN=/path/to/bin
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"verify","version":"1.0"}}}' \
  | timeout 40 "$BIN" | head -c 600
```
A valid response returns `serverInfo.name`, `serverInfo.version`, and `capabilities.tools`.

## Worked example: codebase-memory-mcp v0.9.0 (DeusData)

- Single static ~270MB binary (tree-sitter AST → SQLite knowledge graph, 15 MCP tools, 100% local, no API key/telemetry).
- Security verified from README: SLSA L3 provenance, cosign, SHA-256 checksums published, 0/72 VirusTotal on linux-amd64.
- Hermes is a documented auto-detected surface (`$HERMES_HOME/config.yaml` + skill + fail-open `pre_llm_call` augmentation).
- Registered on `scribe` + `forge` as `mcp_servers.codebase-memory-mcp` pointing at the shared binary with `args: []`. Both YAML parse OK and handshake returned `codebase-memory-mcp v0.9.0` with `tools` capability.
- Backups created (`config.yaml.bak.<ts>`) for both profiles.

## Framework gotchas seen in the same class of task

- **Per-profile HOME isolation**: installing a CLI only into one profile's venv/bin does not put it on another profile's PATH (each profile has its own `home/`). Fix: symlink into the target profile's `home/.local/bin/`, verify under that profile's HOME: `HOME=<target>/home bash -lc 'which <bin>'`.
- **Agent Reach `install --env=auto` is NOT truly read-only**: despite its label, it wrote a skill bundle into the *currently running* profile's `home/.agents/skills/agent-reach/`. Correct wiring: move/copy that skill into the intended profile's `skills/` tree and remove the wrong-profile copy.
- **`npm`-installed CLIs land in the profile's `.npm-global` or `.local/bin`** — confirm the actual binary path, not just the command name.