# Fail-Closed Staging for a Web Control Plane

Use this pattern when a browser UI depends on a locally authenticated gateway/API and LAN exposure requires a perimeter firewall gate.

## Required order

1. Build and test the UI without starting it.
2. Start and validate the new loopback gateway first: expected listener, authenticated capability endpoint, and the routes the UI requires.
3. If the UI must not receive a backend bearer token, keep that token only in an owner-readable gateway/bridge secret file. A loopback bridge may inject it upstream, but never expose it to the browser bundle.
4. Start the UI and the LAN TLS proxy only after backend validation and authoritative firewall proof.

## Failure handling

- If gateway validation fails, do not start the UI.
- Stop and disable both the UI and any credential-injecting bridge. A loopback bridge is security-sensitive and must not remain enabled for a future accidental backend bind.
- If 443 binding, client trust, or Proxmox/LXC policy proof is unavailable, validate the proxy configuration offline and keep its 443 configuration unloaded. A high local TLS port is configuration validation only, never a LAN-release substitute.

## Evidence language

Report build/test and syntax checks separately from runtime proof. Do not describe the deployment as ready unless all of these are evidenced: service active/enabled, correct listener ownership, protected-route denial and valid-login behavior, local TLS trust, firewall readback, and a second-device LAN test when expanding scope.
