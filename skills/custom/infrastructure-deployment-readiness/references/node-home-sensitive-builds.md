# Node Deployers with HOME-Sensitive Tool Shims

Use this when a direct Node deployment needs `HOME` set to the target account because the upstream deployer derives output paths with `os.homedir()`, but `npm`/`node` in the inherited `PATH` is a profile, wrapper, or package-manager shim that also derives its own implementation path from `$HOME`.

## Safe method

1. Read the upstream deployer first. Confirm whether it invokes package tooling by its `PATH` name (for example, `execFileSync('npm', ...)`) and whether the application executable is actually runtime-only.
2. Keep the target `HOME` for the deployer's artifact paths. Do **not** pass an application CLI path as a Node module or positional script argument.
3. Verify a real `npm` implementation that is compatible with the Node runtime that will load native production dependencies.
4. If the inherited `npm` shim is HOME-sensitive, create a private, temporary build-only wrapper named `npm` that executes the verified implementation with the shim's own required context. Prefix that wrapper directory to `PATH` only for the upstream deploy command.
5. Run the upstream deploy interface unchanged. Then prove a native dependency can load with the intended runtime Node (not merely that `npm ci` exited zero).
6. Remove the temporary wrapper. Keep application CLI paths in their documented runtime environment variable or service unit.

## Validation

- Artifact directory resolves to the intended account, not an agent/profile home.
- Build and production installs finish through the upstream deployer.
- A representative native dependency opens/loads under the service's exact Node binary.
- No application listener is live while build and bootstrap/rotation are in progress.

## Pitfalls

- `npm ci` can return success while a native addon is unavailable for the service Node ABI. Test an actual import/open before enabling the service.
- A user-service may start quickly but its child API can fail later; check service state, journal, listener ownership, and HTTP readiness separately.
- Delete temporary wrappers after a successful build so no later session mistakes them for a supported system installation.
