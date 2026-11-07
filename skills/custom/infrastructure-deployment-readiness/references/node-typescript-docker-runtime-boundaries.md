# Node/TypeScript Docker Runtime Boundaries

Use when a TypeScript Node service builds successfully locally but fails after a Docker rebuild/recreate.

## Pre-rebuild checks

1. Read the runtime-stage `COPY` instructions and entrypoint, not only the build stage.
2. Trace every server-side runtime import. A server module must not import frontend-only paths unless the runtime image copies that boundary deliberately.
3. Keep shared pure TypeScript catalogs in a Docker-copied shared/server-safe directory; make frontend modules consume or re-export that one canonical source.
4. Compare the entrypoint interpreter with production dependency installation. If the runtime stage uses `npm ci --omit=dev`, its command interpreter must be a production dependency.
5. Do not use `npx <tool>` as a production entrypoint when it may download packages at startup. Prefer a locked local binary such as `./node_modules/.bin/<tool>` or a compiled Node entrypoint.

## Verification before recreate

- Confirm `package.json` and lockfile classify the interpreter as a production dependency at the same locked version.
- Assert Dockerfile runtime stage copies every server/shared module used at startup.
- Add a static test that checks the runtime `COPY`, production install mode, entrypoint, and prohibited server-to-frontend imports.
- Run the repository test, lint, and build gates.
- For production recovery: back up persistent data first, rebuild/recreate only the failed app service, preserve database/container dependencies, then verify stable container state, listener ownership, UI status, and unauthenticated protected-route denial.

## Safety

Do not reset volumes, rerun unrelated migrations, or roll back a healthy database merely because the application container fails. Stop on a crash loop and use sanitized startup logs to identify the next narrow remediation.
