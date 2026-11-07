# Cross-Profile Config Modification

## Problem

When running under one Hermes profile (e.g., `orchestrator`) with `HERMES_HOME` set to that profile's directory, `hermes config set <key> <value>` always writes to the **running profile's** config — even if you explicitly override `HERMES_HOME` with `env -u HERMES_HOME HERMES_HOME=/path/to/other/profile`.

The `hermes` binary reads the environment at process start, and the profile's wrapper script or session environment keeps `HERMES_HOME` sticky. Environment overrides (`env -u HERMES_HOME`) do NOT reliably redirect writes to a different profile.

## Reliable Workaround

Directly edit the target profile's `config.yaml` using the `patch` tool.

### Example: Change the default profile's model

```yaml
# Target: ~/.hermes/config.yaml  (the default/home profile)
# Current: model.default: deepseek/deepseek-v4-flash
# Desired: model.default: openrouter/owl-alpha

patch(
    mode="replace",
    path="/home/liam/.hermes/config.yaml",
    old_string="  default: deepseek/deepseek-v4-flash",
    new_string="  default: openrouter/owl-alpha",
)
```

### Profile paths

| Profile | Config path |
|---------|-------------|
| Default (home) | `$HOME/.hermes/config.yaml` |
| Named profile | `$HOME/.hermes/profiles/<name>/config.yaml` |
| Current profile | `$HERMES_HOME/config.yaml` (from `echo $HERMES_HOME`) |

### Verification

After editing, verify the change:

```bash
grep -A2 "^model:" /path/to/target/config.yaml
```

## When to Use This

- You're running under an orchestrator profile and need to change another profile's model, provider, or settings
- `hermes config set` or `hermes -p <name> config set` is writing to the wrong config
- You need to make bulk config changes across multiple profiles

## When NOT to Use This

- You're running in the target profile's session — just use `hermes config set`
- The change is in the current profile's config — use `hermes config set`
- The key is a secret/credential — use `.env` or `hermes auth`, not config.yaml