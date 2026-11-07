# Gateway Platform Troubleshooting

Systematic workflow when a gateway platform (Discord, Matrix, Telegram, etc.) won't connect, stays offline, or connects and then disconnects.

## Troubleshooting sequence

Run these in order — each step catches a common failure mode faster than deeper diagnostics.

### Step 1: Is the platform enabled in the profile's `config.yaml`?

The most common and most-missed check. A disabled platform never gets a connection attempt, yet every other diagnostic (token checks, log scraping, process inspection) looks like it's about to find the answer.

```bash
grep -A2 'platforms:' ~/.hermes/profiles/<profile>/config.yaml | grep -E '<platform>:'
# If you see 'enabled: false', that's the root cause.
```

If missing from the `platforms:` section entirely, check whether the profile's `config.yaml` has a standalone top-level `discord:` / `matrix:` / etc. block — these are the per-platform settings. The `enabled:` flag lives there:

```bash
grep -A5 '^<platform>:' ~/.hermes/profiles/<profile>/config.yaml | head -10
```

**Example:** `discord:` block with `enabled: false` means Discord is explicitly disabled — no amount of token config will make it connect.

**Fix:** Change `enabled: false` to `enabled: true` in the profile's `config.yaml`. Then restart the gateway (Step 4).

### Step 2: Is the token in the right file?

The gateway loads tokens from the **profile's `.env` file** (`~/.hermes/profiles/<profile>/.env`), NOT from the profile's `environment` file under the env.d directory.

| File | What the gateway reads |
|------|----------------------|
| `~/.hermes/profiles/<profile>/.env` | **YES** — this is where tokens must go |
| `~/.hermes/profiles/<profile>/environment` | **NO** — this is for session-level env sourcing, not gateway credentials |
| `~/.hermes/.env` (default profile) | Only when running the default profile's gateway |

**Pitfall:** If you created a token file named `environment` (which Hermes asks you about during `hermes setup` for some features), the gateway ignores it entirely. The token must be in the **`.env`** file in the profile root.

**Pitfall:** The gateway's secret scope (`agent/secret_scope.py`) resolves tokens from the profile's `.env`. A token added to `profile-root/environment` is invisible to the gateway. A token in the default `~/.hermes/.env` is invisible to a non-default profile's gateway.

**Verify:**
```bash
# Check the profile has an .env with the right token
cat ~/.hermes/profiles/<profile>/.env | grep -i '<PLATFORM>_BOT_TOKEN'

# Verify the token is valid (use the platform's tool)
# For Discord: ping the gateway API to confirm the token works
```

### Step 3: Check gateway logs for connection errors

```bash
tail -50 ~/.hermes/profiles/<profile>/logs/gateway.log | grep -iE '<platform>|connect|enable|failed|error'
```

Common log patterns and their causes:

| Log pattern | Cause | Fix |
|-------------|-------|-----|
| `enabled: false` in startup config | Platform disabled in config.yaml | Step 1 |
| `Discord bot token already in use (PID N)` | Another gateway holds the same token | Stop the other gateway (`kill N` or `systemctl --user stop hermes-gateway-*.service`) |
| `Connection refused` / `timeout` | Platform API unreachable (network) | Check firewall, proxy, DNS. For Matrix: Cloudflare 502/520, rate limiting |
| `Invalid token` / `401 Unauthorized` | Token is stale, revoked, or belongs to a different bot/app | Reset the token on the platform's developer portal, update `.env` |
| No `✓ <platform> connected` line | Gateway never attempted connection | Step 1 (platform likely disabled) |
| `✓ <platform> connected` then `✓ ... disconnected` | Gateway received SIGTERM (timeout, restart, shutdown) | Check if the gateway process is still alive; the foreground timeout test killed it |

**Cross-reference with `gateway_state.json`:**
```bash
cat ~/.hermes/profiles/<profile>/gateway_state.json | python3 -m json.tool
# Check platforms.<name>.state, pid, updated_at
```

### Step 4: Restart the gateway after config changes

Config changes (token updates, enabling/disabling platforms) do NOT take effect until the gateway restarts:

```bash
# From outside the gateway's process tree (see gateway-restart-pattern.md):
delegate_task(
    goal="Restart the gateway: run `systemctl --user restart hermes-gateway-<profile>.service` then verify with `systemctl --user is-active hermes-gateway-<profile>.service` and check that `journalctl --user -u hermes-gateway-<profile>.service --since '2 minutes ago' --output=cat` shows both connected platforms.",
    context="The service name is hermes-gateway-<profile>.service."
)
```

After restart, verify with:
```bash
systemctl --user is-active hermes-gateway-<profile>.service    # Should say 'active'
tail -5 ~/.hermes/profiles/<profile>/logs/gateway.log          # Should show ✓ <platform> connected
```

### Step 5: Verify the bot appears online

A bot shows online only while something actively runs the gateway process. If Step 4 shows `✓ <platform> connected` in the logs but the platform client (Discord app, Element, etc.) still shows offline:

1. The gateway process may have exited between the log line and now — check `systemctl --user is-active hermes-gateway-<profile>.service`
2. The platform may have cached the old offline state — wait 30-60 seconds for heartbeat to update presence
3. DM the bot or @mention it in a channel — if it responds, it's online despite what the UI shows

## Complete diagnostic one-liner

```bash
P=<profile>
echo "=== Platform enabled? ==="
grep -A2 '^<platform>:' ~/.hermes/profiles/$P/config.yaml | grep enabled
echo "=== Token present? ==="
grep -o '<PLATFORM>_BOT_TOKEN=[^[:space:]]*' ~/.hermes/profiles/$P/.env | sed 's/=.*/=***REDACTED***/'
echo "=== Gateway log (last 10 platform lines) ==="
grep -iE '<platform>|connect|enable|failed' ~/.hermes/profiles/$P/logs/gateway.log | tail -10
echo "=== Gateway state ==="
python3 -c "import json; d=json.load(open('$HOME/.hermes/profiles/$P/gateway_state.json')); print(f\"PID={d.get('pid')}\"); [print(f\"  {p}: {s.get('state')}\") for p,s in d.get('platforms',{}).items()]" 2>/dev/null || echo "(no gateway_state.json)"
echo "=== Service active? ==="
systemctl --user is-active hermes-gateway-$P.service 2>/dev/null || echo "(no systemd service)"
```

## Pitfalls

- **Don't assume the platform is enabled just because it was working before.** Config changes, profile clones, or updates can reset platform enablement. Always check.
- **Don't confuse the profile's `.env` with its `environment` file.** The gateway reads `.env` only. A token in `environment` is invisible to the gateway even if the env.d source tool sees it.
- **Don't rely on a foreground `timeout` gateway run for verification.** The `timeout` command sends SIGTERM after the time limit, killing the gateway and disconnecting all platforms. The log will show `✓ connected` followed by `✓ disconnected` — looking like success followed by a problem.
- **Don't restart the gateway from inside its own session** — see `gateway-restart-pattern.md` for the self-SIGTERM constraint and workarounds.
- **A stale `gateway_state.json`** may show a running PID that no longer exists. Always cross-reference `ps -p <pid>` to confirm the process is alive.