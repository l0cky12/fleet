# Backup Git Cron Scripts

Two no_agent bash scripts that perform nightly git-based backups of local content repositories.

## Obsidian Vault Backup

**Path:** `~/.hermes/profiles/orchestrator/scripts/obsidian-vault-backup.sh`
**Schedule:** Daily at 22:00
**Repository:** `https://github.com/l0cky12/obsidian-vault.git` at `/home/liam/My Vault`

```bash
#!/usr/bin/env bash
set -euo pipefail

VAULT="/home/liam/My Vault"
cd "$VAULT"

git add -A
if git diff --cached --quiet; then
    echo "No changes to commit."
    exit 0
fi
git commit -m "Nightly vault backup: $(date '+%Y-%m-%d %H:%M')"
git push origin main
echo "Vault backed up successfully."
```

## AI-Wiki Backup

**Path:** `~/.hermes/profiles/orchestrator/scripts/ai-wiki-backup.sh`
**Schedule:** Daily at 23:15
**Repository:** `https://github.com/l0cky12/ai-wiki.git` at `/home/liam/Resource/AI-Wiki`

```bash
#!/usr/bin/env bash
set -euo pipefail

WIKI="/home/liam/Resource/AI-Wiki"
cd "$WIKI"

git add -A
if git diff --cached --quiet; then
    echo "No changes to commit."
    exit 0
fi
git commit -m "Nightly wiki backup: $(date '+%Y-%m-%d %H:%M')"
git push origin main
echo "Wiki backed up successfully."
```

## Setup Requirements

Both scripts assume:
1. The target directory is already a git repository
2. `origin` remote is configured and pushable (HTTPS with credential helper or SSH key)
3. The `main` branch exists and has at least one commit

## Script Design Notes

- `set -euo pipefail` ensures the script fails fast on any error
- `git diff --cached --quiet` checks for staged changes before committing — avoids empty-commit errors and keeps cron output clean
- `exit 0` when there's nothing to do means the cron system sees successful completion but produces minimal output ("silent = no changes" pattern)
- The date injects a human-readable timestamp into the commit message for easy identification in git history

## Troubleshooting Git Push Auth Failures

When a cron git backup script reports "Repository not found" (exit code 128) but the repo exists and the stored token has push access, the push failure is an auth-plumbing issue, not a missing repo.

### Diagnostic workflow

1. **Run the script manually** to confirm the failure reproduces (and rule out transient `cd`-to-missing-path errors):
   ```bash
   bash ~/.hermes/profiles/orchestrator/scripts/<script-name>.sh
   ```

2. **Check gh's active account** — this is the #1 cause of silent push failures in backup scripts that used to work:
   ```bash
   gh auth status 2>&1 | grep -E 'Active|account'
   ```
   If the active account differs from the repo owner (e.g. `ldecareaux` active but repo is under `l0cky12`), the credential helper serves the wrong token.

3. **Check for dead credential helper paths** in the global gitconfig. A helper path like `/usr/bin/gh` that doesn't exist causes stderr noise ("accepts 1 arg(s), received 0") but git falls through to the next helper in the chain — so this error is a **red herring** that does NOT block the push; the real issue is what the surviving helper returns:
   ```bash
   git config --global --list | grep credential.helper
   ```

4. **Verify gh credential helper behavior** — gh only serves the active account's token. Requesting a different username returns **nothing** (silent decline, no fallthrough to other stored accounts):
   ```bash
   printf 'protocol=https\nhost=github.com\nusername=TARGET_USER\n\n' | gh auth git-credential get
   ```
   Compare: with the active account's username the helper returns `password=<token>`; with any other username it returns an empty string.

5. **Confirm the target repo is reachable** (non-destructive, masked token):
   ```bash
   GH_TOKEN=$(python3 -c "import yaml;print(yaml.safe_load(open(gh_hosts))['github.com']['users']['TARGET_USER']['oauth_token'])" \
     gh api repos/OWNER/REPO --jq '{full_name,permissions}'
   ```
   Replace `gh_hosts` with the profile's `~/.config/gh/hosts.yml` path. Mask the output so no token text appears.

### Fix options

**Option A — Switch active account (global, restores pre-flip state):**
```bash
git config --global credential.https://github.com.helper ""
git config --global --add credential.https://github.com.helper "!/path/to/real/gh auth git-credential"
# Fix the same for gist.github.com if present
git config --global --add credential.https://gist.github.com.helper "!/path/to/real/gh auth git-credential"
gh auth switch --user TARGET_USER
```
- Fixes pushes from this profile for ALL repos owned by the target user
- May break workflows that push as the other account (e.g. dotfiles PRs via fork)
- Both accounts stay logged in; switch back with the same command

**Option B — Scope GH_TOKEN in the cron script only (zero impact on other workflows):**
```bash
# In the cron script, before git push:
export GH_TOKEN=$(python3 -c "import yaml;print(yaml.safe_load(open('/path/to/hosts.yml'))['github.com']['users']['TARGET_USER']['oauth_token'])" 2>/dev/null)
```
- Only affects this script's git push (gh's credential helper uses `GH_TOKEN` if set)
- No global account switch needed
- Token lives in gh's own hosts.yml, not in plaintext
- Fixes cron pushes but NOT manual pushes from this profile's shell

**Option C — Repo-local credential helper override (validated 2026-10-30, zero impact on other repos):**

Root cause variant: gh's helper answers with the ACTIVE account even when the remote URL or query embeds the target username, so the wrong token (or an anonymous push) is used for a private repo → "Repository not found." Fix: clear the gh helper for this repo and fall back to `git-credential-store`, which reads the stored token from `~/.git-credentials`.

```ini
# Repo-local config. git config CLI drops empty values, so write the section directly:
[credential "https://github.com"]
	helper = ""
	helper = store
```

- The empty-string helper resets the helper list accumulated so far (clearing the global gh helper), then `store` serves `~/.git-credentials` — first matching line wins, so the target user's token must be the first entry for that host.
- Verify before pushing: `printf 'url=https://github.com/OWNER/REPO.git\n' | git credential fill` must return the target username, not the gh active account.
- Scope: only this repo's `.git/config` is touched; all other repos keep their normal helper chain.

### Root cause summary

The failure mode is: something (re-auth, login for another service, profile operation) changed `gh`'s active account. gh's credential helper → active account only → wrong token → "Repository not found." The dead `/usr/bin/gh` helper was present before the break and is a separate (benign) pre-existing misconfiguration.

Check this first any time a git-pushing cron job that was working goes silent. The cron output will show `exit code 128` with the script's own stdout (showing a successful local commit) and stderr saying "Repository not found."
