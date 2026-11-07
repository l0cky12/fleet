# Claude CLI credential rotation — T3/forge usage limit bypass

T3 Code spawns `claude` processes that authenticate to a single Claude
account via `~/.claude/.credentials.json`. When that account hits its
weekly usage limit, swap the credential to another Team Claude account
and restart T3 sessions. This spreads usage across multiple accounts
without multiple T3 config changes.

## Prerequisites

Pre-authenticated credential files live in known rotation directories
(on this host):

| Directory | Contents |
|-----------|----------|
| `~/.claude-accounts/account1/.credentials.json` | Account #1 Team Claude credential |
| `~/.claude_account_2/.credentials.json` | Account #2 Team Claude credential |

The active credential that T3's `claude` processes read is always at
`~/.claude/.credentials.json`.

## Procedure

```bash
# 1. BACKUP the current (rate-limited) credential
cp ~/.claude/.credentials.json ~/.claude/.credentials.json.limited-bak

# 2. SWAP to a different account's credential
cp ~/.claude_account_2/.credentials.json ~/.claude/.credentials.json
chmod 600 ~/.claude/.credentials.json

# 3. VERIFY the new credential (check tier/subscription — must differ from the limited one)
python3 -c "
import json, datetime
o = json.load(open('/home/liam/.claude/.credentials.json'))['claudeAiOauth']
exp = datetime.datetime.fromtimestamp(o['expiresAt'] / 1000)
print(f'active: sub={o[\"subscriptionType\"]} tier={o[\"rateLimitTier\"]} expires={exp}')
"

# 4. RESTART T3 sessions that already loaded the old token
#    Killing the running claude processes forces T3 to spawn new ones
#    that pick up the new ~/.claude/.credentials.json:
pkill -f 'claude.*--session-id'   # Kills all T3-spawned claude sessions
# OR identify running sessions and kill individually:
#   ps aux | grep claude | grep -v grep
#   kill <PID>

# 5. VERIFY — send a cheap prompt in a new T3 session ("hello")
#    The "weekly limit · resets <date>" banner should be gone.
```

## Rotating back

When the original account's limit resets (the `resets <date> <time> (UTC)`
stated in the limit error), swap back:

```bash
cp ~/.claude/.credentials.json.limited-bak ~/.claude/.credentials.json
```

Or swap to account #1 via:

```bash
cp ~/.claude-accounts/account1/.credentials.json ~/.claude/.credentials.json
chmod 600 ~/.claude/.credentials.json
```

## Pitfalls

- **Killing running claude processes IS required.** Merely swapping the file
  does NOT affect already-spawned processes — they loaded the old token at
  launch and will keep hitting the limit until restarted.
- **The credential file is owned by `~/.claude/`** — T3's `claude --mcp-config`
  invocations read it there. Do NOT try to set `CLAUDE_CONFIG_DIR` per-session
  for auth (T3 overrides it). The file swap is the reliable method.
- **Verify the tier differs.** If `rateLimitTier` reads the same value on both
  accounts (e.g. `default_claude_zero`), they share the same usage pool and
  swapping won't help. Check `subscriptionType` for a difference (e.g.
  `enterprise` vs `team` or `pro`).
- **Token expiry is separate from usage limits.** The `expiresAt` field is the
  OAuth token refresh deadline (hours away), not the usage-limit reset. A valid
  token does NOT mean the account has quota remaining — that's enforced
  server-side per account.
- **The limited credential backup is worth keeping.** `^limited-bak` keeps a
  named restore point so you can switch back after the reset without finding
  which account was which.
- **Rotation scripts not necessary.** This is 3-4 one-liner commands; only
  automate when you're rotating across all 5 Team Claude accounts in a
  feedback loop.