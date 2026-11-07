# Matrix Gateway Troubleshooting

## Quick Reference: Log Locations

The gateway logs are **profile-specific**, not global. When troubleshooting Matrix issues:

| Log | Path | What it contains |
|-----|------|------------------|
| Gateway log | `~/.hermes/profiles/<profile>/logs/gateway.log` | Inbound/outbound messages, response timing, adapter connect/disconnect, rate limiting errors, sync errors |
| Agent log | `~/.hermes/profiles/<profile>/logs/agent.log` | Agent loop, tool calls, API latency per call |
| Global agent log | `~/.hermes/logs/agent.log` | May be incomplete if gateway runs under a named profile — always check the profile-specific logs first |

**Cross-reference pitfall:** The global `~/.hermes/logs/agent.log` only contains logs for the default profile's gateway. A gateway started with `--profile <name>` writes to the profile's own log directory, NOT the global one. If you grep the global logs and find nothing, you're looking in the wrong place.

## Diagnosing Matrix Timeout Errors

When the user reports "timeout" or "sending failed" when messaging the bot through Matrix, investigate in this order:

### 1. Is the Matrix adapter connected?

Check the profile-specific gateway log for recent Matrix entries:

```bash
tail -100 ~/.hermes/profiles/<profile>/logs/gateway.log | grep -i matrix | tail -20
```

**Connected** — look for: `Matrix: sent event $...`, `Matrix: logged in as @hermes:...`
**Disconnected** — look for: `Matrix: disconnected`, `No adapter available for matrix`
**Adapter creation failed** — look for: `Platform 'matrix' is registered but adapter creation failed`

If the adapter failed to create, the gateway may need a restart.

### 2. Is the sync loop healthy?

The Matrix adapter uses a long-poll sync loop to receive messages. Each sync call has a 45-second wrapper timeout:

```python
sync_data = await asyncio.wait_for(client.sync(timeout=30000), timeout=45.0)
```

Look for sync errors in the gateway log:

```bash
grep -i "sync error" ~/.hermes/profiles/<profile>/logs/gateway.log
```

Common sync errors and their causes:

| Error | Likely cause |
|-------|-------------|
| `502` (Cloudflare HTML page) | Homeserver behind Cloudflare — Cloudflare returned a gateway error. The HTML body contains a Cloudflare error page. |
| `520` (Cloudflare HTML page) | Origin web server returned an error to Cloudflare — the Matrix homeserver itself is unhealthy. |
| `Timeout context manager should be used inside a task` | Cron standalone delivery path running outside an asyncio task. The message still sends (live-adapter path succeeds) but pollutes logs. See `references/matrix-timeout-fix.md` in the code-reviewer profile for the patch. |
| `Too Many Requests` | The homeserver rate-limited the bot. Usually self-correcting. |

### 3. Are messages being rate-limited?

```bash
grep -i "Too Many Requests" ~/.hermes/profiles/<profile>/logs/gateway.log
```

Rate limiting from the Matrix homeserver causes:
- `Matrix: failed to send to <room>: Too Many Requests` — sent events fail
- `Matrix: redact error: Too Many Requests` — redaction events fail
- User's client shows "sending failed" or red exclamation mark

Rate limits are typically per-minute and self-correct with backoff, but repeated bursts can trigger sustained throttling.

### 4. Measure response time

Every completed Matrix response has a timing line in the gateway log:

```
response ready: platform=matrix chat=... time=178.5s api_calls=3 response=1938 chars
```

- `time` = wall-clock seconds from message receipt to response ready
- `api_calls` = number of LLM API calls made during processing
- `response` = total output character count

**Thresholds:**
- `< 30s` — comfortable. User sees natural conversational pace.
- `30-90s` — noticeable but acceptable for complex tasks.
- `90-300s` — user's Matrix client may show a "sending" progress indicator or time out (Element X's read-receipt timeout is ~60s). The message is still being processed — the user just doesn't see feedback.
- `> 300s` — gateway's own timeout (`agent.gateway_timeout: 1800` by default, 30 min) will still hold, but user experience is poor.

### 5. Cloudflare-specific issues

If the Matrix homeserver is behind Cloudflare (as `matrix.didyoushitmypants.com` is):

1. **Check Cloudflare status** in the sync error HTML content — the body contains Cloudflare's error page with a Ray ID.
2. **502/520 errors** from Cloudflare break the Matrix sync loop. Each sync has a 45s timeout wrapper — if Cloudflare stalls or errors, the sync fails and the adapter loops into a 5s retry. During this window, incoming messages are missed.
3. **Rate limiting** — Cloudflare may add its own rate limiting on top of the homeserver's. Look for Cloudflare-specific HTML responses, not just Matrix JSON errors.
4. **Fix option** — set the DNS record to DNS-only (grey cloud) instead of proxied (orange cloud). Matrix sync uses persistent long-poll connections that don't work well through Cloudflare's HTTP proxy.

### 6. Gateway process health

```bash
# Check if the gateway process is running
ps aux | grep -E 'hermes.*gateway' | grep -v grep

# Expected output includes the profile name:
#   python -m hermes_cli.main --profile orchestrator gateway run

# Check systemd-managed gateways
systemctl --user list-units --type=service 2>/dev/null | grep hermes-gateway
```

A gateway running manually (not as a systemd service) will NOT auto-restart on failure. If killed, the Matrix adapter goes offline permanently until someone restarts it.

### 7. Model provider latency

Long response times are often caused by the model provider, not the Matrix adapter:

Example log showing provider latency:
```
API call #100: model=deepseek/deepseek-v4-flash provider=openrouter in=137214 out=545 total=137759 latency=9.2s
```

Common patterns seen in Matrix response timing:
- `deepseek/deepseek-v4-flash` on OpenRouter: 9-35s per API call, 90-320s total for multi-call turns
- Multi-call turns (api_calls=7-12) are the biggest contributor to long wait times

**Diagnostic:** Compare the `api_calls` count with the `time` in the response-ready line. If 2-3 API calls take 100+ seconds, the provider is slow. If 2-3 API calls take 10-30 seconds but total time is 100+, the bottleneck is processing (tool calls, file I/O, delegation).

## Recovery Steps

### Restart the gateway properly

```bash
# Systemd-managed:
systemctl --user stop hermes-gateway
systemctl --user start hermes-gateway

# Manual process (find PID first):
kill <PID>
python -m hermes_cli.main --profile <name> gateway run

# Note: systemctl restart is preferred — the systemd unit handles dependencies
# and auto-recovery. Manual processes die silently.
```

### After restart, verify Matrix adapter connected

```bash
tail -20 ~/.hermes/profiles/<profile>/logs/gateway.log
```

Look for:
```
Matrix: logged in as @hermes:didyoushitmypants.com
Matrix: initial sync complete, joined N rooms
```

### If adapter creation fails

```bash
# Check dependencies
grep "adapter creation failed" ~/.hermes/profiles/<profile>/logs/gateway.log

# Common cause: nio or maubot dependencies missing
# Fix: install the Matrix plugin dependencies
```

## Root Cause Summary Table

| Symptom | Most likely cause | Confirm by | Fix |
|---------|-----------------|------------|-----|
| "Sending failed" / timeout in Matrix client | Cloudflare 502/520 or homeserver rate limiting | Gateway log shows Cloudflare HTML or "Too Many Requests" | Check Cloudflare config (grey cloud DNS), restart gateway |
| Response takes 2-5 minutes | Model provider latency | Gateway log shows `time=120-300s` with few `api_calls` | Switch to faster model, reduce reasoning_effort, reduce tool calls per turn |
| Bot doesn't respond at all | Adapter disconnected, sync loop failing | Gateway log shows "No adapter available" or repeated sync errors | Restart gateway, check Cloudflare, check homeserver health |
| Intermittent failures | Cloudflare proxying Matrix traffic | Sync errors contain Cloudflare HTML | Switch to DNS-only grey cloud for Matrix homeserver |
