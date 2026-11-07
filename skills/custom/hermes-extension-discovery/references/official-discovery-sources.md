# Hermes Extension Discovery Sources

Use these sources as of 2026-08 for discovery and classification; re-check official docs before asserting current availability or compatibility.

## Native Hermes Desktop UI plugins

- Official Desktop Plugin SDK: https://hermes-agent.nousresearch.com/docs/developer-guide/desktop-plugin-sdk
  - Documents the `$HERMES_HOME/desktop-plugins/<id>/plugin.js` disk-plugin model and `@hermes/plugin-sdk` contract.
  - The docs state that core currently ships no Desktop plugins; treat third-party sources as separate projects.
- GitHub code search — Desktop SDK usage: https://github.com/search?q=%22%40hermes%2Fplugin-sdk%22&type=code
- GitHub code search — install-directory references: https://github.com/search?q=%22desktop-plugins%22+Hermes&type=code

## Other Hermes extension surfaces

- Plugin surface map / general plugin guide: https://hermes-agent.nousresearch.com/docs/developer-guide/plugins
  - Use to distinguish Desktop UI, dashboard, Python/gateway, provider, memory, and other extension types.
- Official examples: https://github.com/NousResearch/hermes-example-plugins
  - Reference implementations spanning multiple extension surfaces. Inspect each example before calling it Desktop-compatible.
- Community venue: Nous Research Discord, `#plugins-skills-and-skins` (identified in the official general plugin guide as the promotion channel for independent integrations).

## Review checklist before installation

1. Verify the extension type from its source code and install documentation.
2. Confirm the requested active profile and use its `$HERMES_HOME`.
3. Review dependencies, permissions, backend/API routes, network destinations, and secret requirements.
4. Confirm version compatibility and active maintenance.
5. Obtain explicit approval before copying files, installing dependencies, enabling a plugin, or restarting a gateway.
