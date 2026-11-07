# Distribution install + staged promotion (smoke-test → real)

Worked example: installing the `work-email-manager` profile for REAL after it
had been built and smoke-tested under a throwaway `-test` staging name, then
deleting the staging profile. Use this when a profile is authored in a repo
(with `distribution.yaml`) and needs to be installed under its real name while
preventing a duplicate/stale staging profile from lingering.

## Install from a local repo distribution (the real-name install)

The repo carries a `distribution.yaml` manifest at its root. Install under the
REAL name (not the `-test` staging name):

```bash
hermes profile install /path/to/repo --name work-email-manager -y
```

- `--name` overrides the manifest name if needed (default: read from manifest).
- `source` may be a git URL or a local dir containing `distribution.yaml`.
- Output confirms: distribution name/version, author, hermes_requires,
  `env_requires` (listed as "required, needs setting"), the target profile
  path, and a "Next: copy .env.EXAMPLE to .env" hint.
- It does NOT auto-create the runtime `.env` — you must wire it (below).

## Wire the runtime .env after install (user-owned, never committed)

The distribution ships only `.env.EXAMPLE` templates (root + `config/`). The
runtime `.env` is user-owned and lives at the installed profile root:

```bash
P=/home/liam/.hermes/profiles/<profile>
cp "$P/.env.EXAMPLE" "$P/.env" && chmod 600 "$P/.env"
```

- `env_requires` entries (e.g. `GOOGLE_TOKEN_WORK`) become actual lines. Refer
  to the token by path only — never bake token bytes into any committed file.
- Provision the LLM provider API key (e.g. `OPENROUTER_API_KEY`) from a
  known-good source (a running profile's `.env`) WITHOUT echoing the value;
  verify it against the provider auth endpoint first (OpenRouter:
  `curl -s -o /dev/null -w "%{http_code}" https://openrouter.ai/api/v1/auth/key
  -H "Authorization: Bearer $KEY"` → expect 200) before copying.
- `.env` is gitignored; keep credentials out of the repo.

## Smoke test before declaring done

`hermes -p <profile> chat -q "Reply with exactly: OK"` must return a real
assistant reply and exit 0. If it reaches model resolution then fails with
"No API key found for provider '<provider>'", that is a CREDENTIAL blocker (not
a config failure) — provision the API key, not a config change.

## Confirm before cleanup

- `hermes profile list` shows the real profile with the correct model/provider.
- `hermes -p <profile> skills list --source local --enabled-only` shows exactly
  the intended locally-owned skills; the presence of the full bundled catalog
  on disk is expected unless a `.no-bundled-skills` marker exists — only the
  enabled set (authoritative CLI list) matters.
- `find <profile>/cron -type f | wc -l` == 0 (scheduled jobs stay disabled by
  default).
- `hermes -p <profile> config check` yields no errors.
- `.env` key names present (use `grep -oE '^[A-Z_]+='` for names only — note
  secret values get redacted on that line).

## Clean up the throwaway staging profile (only the named one)

```bash
hermes profile delete work-email-manager-test -y   # -y skips the preview
```

Then assert the dir is gone and the real one is untouched:
```bash
ls -d /home/liam/.hermes/profiles/work-email-manager-test   # -> No such file
ls -d /home/liam/.hermes/profiles/work-email-manager        # -> exists
ls -d /home/liam/.hermes/profiles/work-email-manager*       # -> exactly 1 hit
```

Capture the profile list BEFORE and AFTER (`hermes profile list`) to prove no
other live profile changed.

## Pitfalls

- Do NOT install under the `-test` staging name as the "real" install — install
  under the real name, and delete the staging profile only after the real one
  passes confirmation.
- Zeroing in on the enabled skill set (not the on-disk catalog) is the correct
  check for "all N skills present".
- A deploy that passes config check but can't reach the model is a credential
  gap; report it as such separately from configuration success.
