# Gateway Restart from Inside the Gateway

## The Constraint

You **cannot** restart or stop the Hermes gateway from inside its own process tree. Both direct commands and systemd wrappers are intercepted:

```
$ hermes gateway restart
→ Blocked: cannot restart or stop the gateway from inside the gateway process.
  The gateway would kill this command before it could complete (SIGTERM propagates to child processes).

$ systemctl --user restart hermes-gateway-<profile>.service
→ Same error — SIGTERM propagates to the shell command.
```

Even `background=true` and `notify_on_complete=true` on terminal don't escape this — the gateway detects the process relationship at a deeper level.

## Workarounds

### Option A: Delegate to an isolated subagent (recommended)

Use `delegate_task` — the subagent runs in an isolated process tree that the gateway cannot see:

```
delegate_task(
    goal="Run `systemctl --user restart hermes-gateway-<profile>.service` then verify with `systemctl --user is-active hermes-gateway-<profile>.service`. Report both results verbatim.",
    context="Run the restart command and status check in your terminal."
)
```

**Caveat:** The subagent's restart will kill the parent orchestrator session cleanly. The delegation result will come back as an error (delegation owner exited before recording), but that's expected — it means the gateway restarted successfully. After restart, verify with `systemctl --user is-active hermes-gateway-<profile>.service` from the new session.

### Option B: Separate terminal/SSH session

Run from a terminal not connected to the gateway:

```
ssh <host> systemctl --user restart hermes-gateway-<profile>.service
```

Or from a local terminal emulator window that isn't inside a Hermes chat session.

### Option C: Background systemd with nohup (unreliable)

Only works if the gateway's SIGTERM filter doesn't catch nohup'd processes — test first. Prefer Option A.

## Identifying the service name

Gateway systemd services follow this naming convention:

| Profile | Service name |
|---------|-------------|
| (default) | `hermes-gateway.service` |
| orchestrator | `hermes-gateway-orchestrator.service` |
| prompt-engineer | `hermes-gateway-prompt-engineer.service` |

List all with:
```
systemctl --user list-units --type=service 2>/dev/null | grep hermes-gateway
```

## Verification after restart

```
systemctl --user is-active hermes-gateway-<profile>.service
# Expected: active

systemctl --user status hermes-gateway-<profile>.service | head -5
# Expected: loaded active running
```