# Node TypeScript Docker Runtime Recovery

Use when a Dockerized Node/TypeScript service builds successfully but crash-loops after a production image replacement.

## Safe recovery pattern

1. Preserve the database container and volumes. Before an approved additive schema migration, take an owner-controlled, integrity-checked backup. Apply only the reviewed migration and verify schema metadata rather than production records.
2. Read sanitized container startup logs and inspect the final Docker stage against the server entrypoint and transitive imports.
3. Fix runtime closure before retrying:
   - Server code must not import frontend-only paths such as `src/` if the runtime stage does not copy them.
   - Put definitions needed by both server and frontend in one non-React server/shared module that is copied into the runtime image.
   - If the runtime uses `npm ci --omit=dev`, every interpreter invoked at startup (for example `tsx`) must be a pinned production dependency. Invoke the local binary directly; do not rely on `npx` to download it at startup.
4. Add focused tests for the Docker copy/import boundary and production-dependency/entrypoint relationship. Then run the project test, lint, and build gates.
5. Obtain an independent read-only review after a failed deployment before rebuilding. Recreate only the affected application service with `--no-deps`; do not rerun migrations or restart the database.
6. Verify stable non-restarting state in two snapshots, intended port publication/listener, unauthenticated UI success, protected-route authentication denial, and unchanged database-container identity/health. Do not print response bodies, cookies, tokens, database records, or backup locations.

## Common false confidence signals

- A successful frontend build does not prove TypeScript server imports resolve in a slim runtime image.
- `npm ci --omit=dev` succeeding does not prove the Docker CMD executable exists.
- A recreated container is not healthy until it survives a stability interval and functional probes pass.
