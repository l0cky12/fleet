# Lean Linux/sysadmin profile build — session notes

Worked example from building `linux-sysadmin` (a local-only Linux sysadmin / Bash
automation specialist). Captures two reusable techniques: PEP-668 tool
provisioning for shellcheck, and provider smoke-test credential triage.

## 1. Provisioning shellcheck in a PEP-668 (venv-only) environment

Host policy blocks system `pip` (PEP 668), so install CLI tooling into a shared
per-tool venv under the Hermes tree, then reference the absolute binary path in
the profile's SOUL.md/skill so sessions never depend on PATH.

```bash
python3 -m venv /home/liam/.hermes/venvs/shellcheck
/home/liam/.hermes/venvs/shellcheck/bin/pip install shellcheck-py
/home/liam/.hermes/venvs/shellcheck/bin/shellcheck --version   # 0.11.0, verified
```

**Pitfall:** there is NO pip package literally named `shellcheck`; `pip install
shellcheck shellcheck-py` fails with "No matching distribution found for
shellcheck". The `shellcheck-py` wheel (MIT) bundles and installs the upstream
koalaman/shellcheck binary (GPL-3.0). Treat `shellcheck-py` as the single pip
package that delivers both projects — do not add a separate `shellcheck` pip
requirement.

**Proof pattern:** verify both lint directions, not just `--version`:
- script with a finding → `shellcheck` exits 1, reports a code (e.g. SC2086)
- clean script → exit 0
The same venv binary is referenced in the profile skill and SOUL.md.

## 2. Provider smoke-test triage — "HTTP 401: User not found."

A fresh profile's `chat -Q -q "Reply with exactly: SMOKE_OK"` returning
`HTTP 401: User not found.` is usually a **credential** problem, not a
profile-isolation defect. Diagnose with two checks before reporting a build bug:

1. **Curl the real endpoint.** The OpenRouter `/api/v1/models` endpoint is
   PUBLIC and returns HTTP 200 even with a dead/expired key, so it is NOT a
   valid auth test. Test the actual generation path instead:

   ```bash
   KEY=$(grep '^OPENROUTER_API_KEY=' ~/.hermes/.env | cut -d= -f2-)
   curl -s -o /tmp/chat.json -w "%{http_code}" \
     https://openrouter.ai/api/v1/chat/completions \
     -H "Authorization: Bearer $KEY" -H "Content-Type: application/json" \
     -d '{"model":"deepseek/deepseek-v4-flash-0731","messages":[{"role":"user","content":"hi"}],"max_tokens":5}'
   # 200 = key valid; 401 {"message":"User not found."} = key invalid/expired at provider
   ```

2. **Run the same smoke against a pre-existing known-working profile** with the
   same key (e.g. `hermes -p devops-engineer chat -Q -q ...`). If it fails
   identically, the key is bad globally — every profile shares it — so the new
   build is not at fault. Report it as an environment/credential blocker,
   separate from structural validation (which still all passes: `config check`
   exit 0, correct model/toolsets/skills).

Fix = refresh/rotate `OPENROUTER_API_KEY` in `~/.hermes/.env` and the profile's
`.env`, then rerun the smoke. Never claim a profile is broken (or fixed) from a
401 without this cross-check.

## Summary of a lean profile build

- `hermes profile create NAME --no-skills --no-alias --description "..."`
- explicit `config.yaml`: model/provider, finite `max_turns`, `approvals.mode:
  manual`, `security.redact_secrets: true`, CLI toolsets exactly
  `terminal,file,web,skills`, `mcp_servers: {}`, current `_config_version`.
- one umbrella skill at `<profile>/skills/<class>/SKILL.md`; cross_profile=True
  needed to write it from another profile (the task explicitly authorized it).
- validate: `profile show`, `config check` (exit 0), `tools list` (effective
  allowlist), `skills list --source local --enabled-only`, `mcp list` (empty),
  provider smoke chat.
