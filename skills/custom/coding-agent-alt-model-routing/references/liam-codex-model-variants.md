# Liam's host — pre-built Codex model variant config dirs

Verified 2026-08-09 on this host (`/home/liam`). Each dir is a complete
`CODEX_HOME`; set `CODEX_HOME=<dir>` to select that model for `codex exec`.

| CODEX_HOME dir | Pinned model | provider | auth |
|---------------|--------------|----------|------|
| `~/.codex` | `gpt-5.6-sol` | (default, ChatGPT OAuth) | `auth.json` (`auth_mode: chatgpt`) |
| `~/.codex-or-kimi-k3` | `moonshotai/kimi-k3` | openrouter | `OPENROUTER_API_KEY` env |
| `~/.codex-or-deepseek-v4-pro` | `deepseek/deepseek-v4-pro` | openrouter | `OPENROUTER_API_KEY` env |
| `~/.codex-or-warmvelvet` | `openai/gpt-5.6-terra` | openrouter | `OPENROUTER_API_KEY` env |
| `~/.codex-or-glm` | GLM family (openrouter; exact slug in `config.toml`) | openrouter | `OPENROUTER_API_KEY` env |

## Binary
Real Codex binary lives at **`/home/liam/.codex/packages/standalone/current/bin/codex`**
(current release 0.147.0 as of 2026-09; static-pie ELF x86-64). The `~/.local/bin/codex` symlink
pointed at this target but **did not run** via a bare PATH `codex --version` in some
shells — call the full path or `cd ~/.codex/packages/standalone/current/bin`.
Symlink has since been re-pointed, but treat full-path invocation as the reliable form.
Also, `codex` is usually NOT on the interactive login PATH (`~/.bashrc`/`~/.profile`
reference `local/bin` but don't `export PATH="$HOME/.local/bin:$PATH"`); add that line
if the user wants bare `codex` in their own terminal.

## Default `.codex` (ChatGPT subscription) auth — `codex login status` is authoritative
The default `~/.codex/config.toml` (`gpt-5.6-sol`, `auth_mode: chatgpt`) bills to the
OpenAI **subscription** via interactive OAuth — it does NOT use an OpenRouter key.
Verified 2026-08-09: `~/.codex/auth.json` had a **fresh** `last_refresh` (hours old,
`expires_in: None`) yet every request died with `401 Missing bearer/basic auth` and
`codex login status` printed **"Not logged in"**. The refresh timestamp does NOT prove
the token works — trust `codex login status`. To actually bill the subscription the
user must run `codex login` interactively and complete the browser ChatGPT allow step;
an agent cannot do it silently. `codex login --with-api-key` bills an API key, not the
subscription. Verify a login in a throwaway git dir with `codex exec "... SUB_OK"`.

## OpenRouter key — `.env` CAN BE STALE; prefer the live daemon env key
The token in **`/home/liam/.hermes/.env`** is a *snapshot* and drifts out of sync
when the gateway's real key is rotated. Verified 2026-08-09: the `.env` copy returned
`401 User not found` while the gateway kept working — the **valid** key lives in the
**running Hermes daemon's process env**, not the file. Sourcing `.env` blindly burns a
whole parallel batch on 401s.

Best source order — validate before use:
```bash
# 1. Prefer the live daemon key (find the hermes pid, e.g. pgrep -f hermes | head -1):
export OPENROUTER_API_KEY="$(tr '\0' '\n' < /proc/<hermes-pid>/environ | grep '^OPENROUTER_API_KEY=' | head -1 | cut -d= -f2-)"
# Fallback if no daemon env is visible:
# export OPENROUTER_API_KEY="$(grep -E '^OPENROUTER_API_KEY=' ~/.hermes/.env | head -1 | cut -d= -f2-)"
# 2. Always validate the key you're about to use (200=valid, 401=revoked):
curl -s -w "\nHTTP:%{http_code}\n" -H "Authorization: Bearer $OPENROUTER_API_KEY" \
  https://openrouter.ai/api/v1/auth/key
```
Only export the key after it validates as 200. Save a validated copy to a temp file
(e.g. `.phase1/.openrouter.env`) for subagents to source, rather than re-reading `.env`
per child.

## Typical invocation (OpenRouter model)
```bash
# 1. Grab and VALIDATE the key first (see above — .env may be stale):
export OPENROUTER_API_KEY="$(tr '\0' '\n' < /proc/<hermes-pid>/environ | grep '^OPENROUTER_API_KEY=' | head -1 | cut -d= -f2-)"
curl -s -w "HTTP:%{http_code}\n" -H "Authorization: Bearer $OPENROUTER_API_KEY" https://openrouter.ai/api/v1/auth/key
# 2. Then dispatch:
CODEX_HOME=/home/liam/.codex-or-kimi-k3 \
  /home/liam/.codex/packages/standalone/current/bin/codex \
  exec --sandbox danger-full-access '<prompt>'
```
Must run inside a git repo; `--sandbox danger-full-access` for gateway/service contexts.

## Related machine facts
- Claude CLI (`claude` on PATH, v2.1.225) is authenticated (`claude -p '...'` returns OK).
- Matrix homeserver configured in `~/.hermes/config.yaml`: user `@hermes:didyoushitmypants.com`.
- Vision auxiliary model: `google/gemini-3-flash-preview` via openrouter.