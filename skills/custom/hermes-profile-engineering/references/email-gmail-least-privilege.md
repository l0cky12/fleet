# Email/Gmail Least-Privilege Audit Notes

This reference records a reusable audit pattern for email-focused Hermes profiles.

## Evidence to inspect

For each candidate profile, inspect the effective runtime state rather than metadata alone:

```bash
hermes -p <profile> tools list
hermes -p <profile> skills list --source local --enabled-only
hermes -p <profile> mcp list
```

Then read:

- `<profile>/config.yaml`
- the enabled email skill's implementation and scripts
- every MCP command target named under `mcp_servers`

`profile.yaml` and `README.md` are useful documentation but may be community conventions, not the runtime manifest.

## Draft-only Gmail boundary

A profile is not draft-only merely because its SOUL.md says not to send. Search the implementation for send paths and registered actions:

```bash
search_files(pattern="messages.send|gmail send|gmail reply|drafts.create", path="<profile>")
```

A wrapper that exposes `messages.send`, reply, or unrestricted modify is not suitable as-is. A wrapper with no draft operation cannot be made draft-capable by YAML alone.

OAuth scope and execution boundary are separate controls. Draft-capable Gmail authorization should be paired with a dedicated server/wrapper that exposes only the required read/search and draft create/update/list operations. Do not reuse a broad Google MCP server with all tools enabled or scopes covering Gmail modify plus unrelated Google services.

Enabling terminal to invoke a script also grants arbitrary shell access; prefer a dedicated, service-gated MCP surface for a narrow specialist. Use manual approvals for draft writes.

## Reporting rule

Separate:

1. existing profile identity and currently effective tools/skills;
2. current credential and implementation capabilities;
3. YAML/config changes;
4. implementation changes required before the requested least-privilege guarantee is real.

Do not report configuration-only success when the underlying handler still contains a send operation.
