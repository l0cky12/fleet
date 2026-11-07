# Root-Owned HTTPS Ingress Preflight

Use before installing a root-owned reverse proxy for a loopback-only application.

## Fail-closed prerequisites

1. Confirm explicit approval for the exact LAN address, TCP 443, proxy software, and upstream.
2. Confirm an administrator execution path is available **before** creating root-owned config, state, or unit files. If it is unavailable, stop without partial installation; do not substitute a user service or grant capabilities.
3. Select a root-trustworthy proxy executable:
   - preferred: verified distribution package;
   - otherwise: a root-owned executable reachable only through root-owned, non-group/world-writable ancestor directories.
4. Do not accept a locally observed version or hash alone as root-execution provenance. A binary below an application user's home directory is normally not suitable, even if the file mode looks restrictive.
5. Keep config, internal-CA/TLS state, runtime state, logs, and systemd unit in root-owned paths. The proxy must not write beneath user-controlled config or home paths.

## Minimal secure topology

- Bind exactly the approved LAN IP on `:443`; never `0.0.0.0` or a wildcard.
- Disable the proxy's externally reachable admin API and prevent an unapproved `:80` redirect listener.
- Configure exactly one upstream: the approved loopback listener.
- Preserve loopback-only backend bindings; test every backend port through the host's LAN IP and require connection refusal.
- Enable and restart only the new proxy service during persistence validation. Recheck the unrelated dashboard/service health afterward.

## Evidence receipt

Record, without secrets:

- privileged execution and trusted-binary provenance;
- root config/unit/state paths, ownership, and modes;
- root config validation;
- exact listener bindings and upstream;
- HTTPS login response, unauthenticated protected-route denial, authenticated success, and certificate trust behavior;
- restart proof; and
- whether firewall/NAT/port-forward changes were intentionally not made.
