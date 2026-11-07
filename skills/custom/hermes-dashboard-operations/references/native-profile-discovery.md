# Native Dashboard Profile Discovery Notes

## Relevant implementation behavior

- `hermes dashboard` is the browser SPA; `hermes serve` starts the shared backend in headless mode. They are not interchangeable for a browser dashboard service.
- The dashboard profile endpoint, `GET /api/profiles`, delegates to `hermes_cli.profiles.list_profiles()`.
- `list_profiles()` returns the default machine home plus valid directories under `<machine-root>/profiles/`.
- Unified named-profile launches may re-exec as `-p default ... --open-profile <name>`. This keeps the dashboard machine-scoped and merely preselects a profile in the switcher.

## Auth-safe validation

Do not disable dashboard authentication to call `/api/profiles`.

1. Check the unauthenticated response is an expected `401` (auth gate still on).
2. Confirm `/api/health` is `200` and `/login` returns HTML.
3. Run `list_profiles()` under the exact machine root used by the service.
4. When authenticated access is available, compare `/api/profiles` names to that output.

This demonstrates both correct native browser serving and the profile list the protected API will present without reading or exposing credentials.
