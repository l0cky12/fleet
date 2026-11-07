# Web Control-Plane Source Audit

Use this reference when assessing any self-hosted browser application that can operate an agent, terminal, service manager, files, profiles, plugins, or a privileged backend.

## Required source inspection map

Before install or network exposure, inspect:

1. `README`, `package.json`/lockfile, production entry point, development server config, Docker/Compose files, and supplied service units.
2. Every listener: default port, `HOST`/`PORT` override, bind address, dev-only child processes, backend/gateway fallback ports, and proxy targets.
3. Authentication middleware and login routes: behavior when password/secret is absent, bootstrap/default credentials, protected-route guard, rate limit, sessions, TTL, and logout/revocation.
4. Browser boundary: client-build substitutions such as `VITE_*` or environment injection, cookie `Secure`/`HttpOnly`/`SameSite` flags, CORS/forwarded-header handling, and TLS support.
5. Persistence: relative working-directory state, databases, run/log directories, and optional external stores.
6. Privileged capabilities: terminal execution, file writes, service control, agent/plugin/profile/config changes, and gateway/API tokens.

## Production decision rules

- Development mode is never the persistent LAN mode when it broad-binds, permits all hosts, starts a backend automatically, or uses permissive CORS.
- Optional authentication is an exposure blocker. Generate and store a strong password before any listener; use an owner-only secret file and never emit it in commands, status output, or reports.
- If a token is injected into client assets, treat it as browser-exposed. Do not supply a privileged backend token; use no token or a constrained dedicated token only after separate review.
- Bind the app and its backend to loopback on distinct non-conflicting ports. Publish only HTTPS through a same-origin reverse proxy.
- Validate external perimeter policy outside an LXC. Container-local absence of firewall tools does not prove the intended policy.
- Treat a missing/unknown compatible backend API as a functional gate. Do not change an unrelated existing dashboard merely to satisfy it.

## Acceptance evidence

Require same-run evidence for: enabled/active unit, expected listener owners, loopback app/backend ports, HTTPS proxy success, unauthenticated denial, trusted-origin policy, secret permissions, service-only restart, and unchanged unrelated services. Validate both the installed runtime path and the source path; they can differ.
