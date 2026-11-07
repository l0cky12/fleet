# Discord gateway UX: reducing message splitting

## Why it matters for orchestration

The orchestrator makes many tool calls per task — reads, dispatches, verifications.
By default, every tool progress message is posted as a separate Discord message,
causing rapid message splitting and spam. The user noticed this ("how can I get
Discord to not spit each thing own messages") and preferred a collapsed view.

## The fix: `display.tool_progress: new`

In `~/.hermes/config.yaml`, under the `display:` top-level key:

```yaml
display:
  tool_progress: new       # one line per turn, updated in place
  # instead of:
  # tool_progress: all     # one message per tool call (default)
```

- `new`: gateway posts one progress line per turn and updates it as tool calls
  complete. Messages arrive as a single line instead of a stream of separate
  messages.
- Values: `all` (default — verbose, splits across Discord 2000-char limit),
  `new` (collapsed), `off` (no progress shown).
- Changing this key requires a gateway restart (`systemctl --user restart
  hermes-gateway-orchestrator.service` or `hermes gateway restart`), which
  CANNOT be done from inside the gateway session itself (would kill the
  connection carrying the command).

## What `new` does NOT fix

- Discord's hard ~2000-char message limit still applies. Genuinely long outputs
  (research reports, large code blocks) will still split into multiple messages.
  For those, send the output as a file attachment instead: user says "send as
  file."

## Alternative platforms for long outputs

| Platform | Text limit | Notes |
|----------|-----------|-------|
| Discord  | ~2000 chars | Splits long messages |
| Telegram | 4096 chars | Medium-length works better |
| Matrix   | No hard limit (relay-dependent) | Already connected on user's homeserver, best for long reports |
| Buzz (Nostr) | No protocol limit, relay-dependent | Not configured; needs CLI build + Nostr identity |
