# Existing-profile model/provider switch

Use this evidence pattern when changing only the model/provider in an existing profile.

## Safe sequence

1. Read the target profile config and capture `profile show` plus `config get model --json`.
2. Inspect `hermes --help`; if the launcher is absent from `PATH` or system dependencies are incomplete, use the existing source launcher with its installed venv Python. Do not install dependencies into the profile.
3. Apply only the two requested fields through the profile-scoped CLI:
   ```bash
   hermes --profile PROFILE config set model.default PROVIDER_MODEL
   hermes --profile PROFILE config set model.provider PROVIDER
   ```
4. Re-run `profile show` and `config get model --json`.
5. Run `config check` with the same profile scope and preserve its exit code/output. Optional missing credentials are warnings; distinguish them from invalid config.
6. Verify unrelated config was preserved by comparing the pre-change and post-change parsed config with only `model.default` and `model.provider` allowed to differ. For a small YAML file, an exact comparison of all lines after the model block is also useful.

## Evidence pattern

A valid switch should show both profiles resolving to the requested exact model/provider, `config check` exit code 0 for each, and an explicit unchanged-config comparison. `profile show` also records operational context such as gateway state and profile path; do not treat a running/stopped gateway difference as a model-validation result.

## Pitfalls

- Direct patch tools may refuse writes to Hermes security-sensitive config files. That is a reason to use the supported CLI setter, not to bypass safeguards or rewrite the whole file.
- Do not infer success from a changed YAML line alone; validate through Hermes's resolver and scoped config check.
- Do not report every unset optional environment variable as a failure. Report only required configuration errors or provider smoke blockers.
