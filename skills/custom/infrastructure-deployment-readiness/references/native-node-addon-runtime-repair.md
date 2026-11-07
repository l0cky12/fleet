# Native Node Add-on Runtime Repair for User Services

Use this when a Node-based user service is enabled but dies immediately before binding its expected API port, especially after a package/runtime upgrade or copied runtime tree.

## Symptom pattern

- `systemctl --user start <unit>` succeeds, but `is-active` becomes `inactive` seconds later.
- The journal reports a native module load error such as “Could not locate the bindings file.”
- The service can misleadingly end with `status=0/SUCCESS`: an application may catch initialization errors, let its API child exit with code 0, and a parent runner may then also exit 0. In that case `Restart=on-failure` does not retry.

Treat a successful `systemctl start` as process-launch evidence only. It is not application-readiness evidence.

## Minimal, source-preserving recovery

1. Stop only the affected service if it is still running. Do not restart unrelated listeners.
2. Capture the actual Node binary from the unit `ExecStart`; check its version and ABI (`node -p 'process.versions.modules'`). Native add-ons are tied to that ABI.
3. Confirm the error in the affected unit journal and inspect the package’s binding candidates without reading credentials or application configuration.
4. In the deployed runtime—not the upstream source checkout—restore the native add-on for the exact package version and exact service Node ABI. Prefer the package-supported install/rebuild route. If it leaves a generated build tree but does not execute the generated Makefile successfully, the validated recovery is:
   - run the package’s `node-gyp configure --release` using the same Node toolchain;
   - invoke `make -C build BUILDTYPE=Release` from the add-on package directory;
   - verify the resulting `.node` artifact exists; and
   - verify `require('<package>')` succeeds under the same Node binary.
5. Start only the affected service and use bounded health probes for all required UI/API ports. Do not infer readiness from the supervisor state.
6. Complete the normal persistence, listener, auth, CORS, and restart checks.

## Safety boundaries

- Do not patch upstream application code or use an application executable as a Node module entrypoint to work around the failure.
- Rebuild only the deployed runtime dependency and report the generated artifact directory plus the user-service enablement symlink as changed paths.
- Do not print secrets, access tokens, or response bodies when probing authenticated endpoints.

## Why the explicit load test matters

A native add-on artifact can exist yet be compiled for a different Node ABI. `node -e 'require("<package>")'` with the service Node binary validates load compatibility before the service is exposed again.
