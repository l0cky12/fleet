---
name: google-multi-account
description: "Set up and switch between multiple Google accounts (personal + work/school) with separate OAuth tokens."
version: 1.0.0
author: Hermes
license: MIT
platforms: [linux, macos, windows]
required_credential_files:
  - path: google_client_secret.json
    description: Google OAuth2 client credentials (downloaded from Google Cloud Console)
metadata:
  hermes:
    tags: [Google, OAuth, multi-account, Gmail, Calendar, Drive]
    related_skills: [google-workspace, google-api-direct]
---

# Google Multi-Account

Set up and switch between multiple Google accounts (e.g., personal Gmail + work/school Workspace account) using the `--account` flag. Each account gets its own token file under `~/.hermes/` named `google_token_{label}.json`.

## Prerequisites

- `google-workspace` skill installed (it provides the `google_api.py` and `setup.py` scripts)
- `google_client_secret.json` at `~/.hermes/` (or the profile directory)
- `googleapiclient` installed in a venv (at `/home/liam/.hermes/venvs/google-workspace/bin/python3`)

## Token File Naming

| Account label | Token file |
|---|---|
| `personal` (default) | `~/.hermes/google_token_personal.json` |
| `work` | `~/.hermes/google_token_work.json` |
| Any label | `~/.hermes/google_token_{label}.json` |

The scripts fall back to `google_token_personal.json` if no `--account` is specified. Legacy `google_token.json` is auto-migrated to `google_token_personal.json` on first run.

## References

- `references/admin-allowlist.md` — Google Workspace admin allowlisting for OAuth apps
- `references/custom-scope-reauth.md` — Re-authorize with a custom/narrowed scope set (bypasses setup.py's hardcoded scopes)
- `templates/reauth_custom_scopes.py` — Standalone script template for custom-scope re-auth (copy, edit SCOPES, run)

## Setting Up a Second Account

### Step 1: Define shorthands

```bash
GAPI="/home/liam/.hermes/venvs/google-workspace/bin/python3 /home/liam/.hermes/profiles/orchestrator/skills/productivity/google-workspace/scripts/google_api.py"
SETUP="/home/liam/.hermes/venvs/google-workspace/bin/python3 /home/liam/.hermes/profiles/orchestrator/skills/productivity/google-workspace/scripts/setup.py"
```

### Step 2: Run OAuth for the new account

**Limitation:** `setup.py` has a naming collision — `TOKEN_PATH` is both a module-level `Path` constant and a function. The constant wins, so neither `--account` nor `GOOGLE_ACCOUNT` affects where tokens are saved. The env var workaround only works for `--auth-url` (which doesn't use `TOKEN_PATH`), but **not** for `--auth-code` or `--check` (which save/read the wrong path).

For the standard scope set (the full list in setup.py's `SCOPES`), use the symlink approach:

```bash
# Symlink the work token so setup.py finds it at the hardcoded path
ln -sf google_token_work.json \
  /home/liam/.hermes/profiles/orchestrator/google_token.json
# Then run setup.py (no env var needed)
$SETUP --auth-url
```

For **custom scopes** (e.g. `calendar.readonly` instead of `calendar`), see `references/custom-scope-reauth.md` — it has a standalone script that avoids setup.py entirely.

Send the URL to the user. They sign in with the second account (e.g., work/school).

### Step 3: Exchange the code

User pastes back the redirect URL. Run:

```bash
$SETUP --auth-code "THE_CODE_URL"
```

**Note:** The token is saved to `google_token.json` (the hardcoded path). If you used a symlink in Step 2, the write goes through the symlink to the correct file.

### Step 4: Verify

```bash
$SETUP --check
$GAPI --account work gmail search "is:unread" --max 3
```

`google_api.py` (`$GAPI`) DOES support `--account`, unlike setup.py.

## Daily Usage

Prefix any command with `--account <label>` to target that account:

```bash
# Personal account
$GAPI --account personal calendar list
$GAPI --account personal gmail search "is:unread"

# Work account
$GAPI --account work calendar list
$GAPI --account work drive search "budget"

# Both accounts in one go — run two commands
$GAPI --account personal calendar list --start ... --end ...
$GAPI --account work calendar list --start ... --end ...
```

## Calendar & Tasks Routing

When the user has both personal and work accounts, target the **right account** based on the operation type:

| Command class | Target | Examples |
|---|---|---|
| **Write/create** (calendar events, tasks) | **Personal** account only | "put this on my calendar", "add to tasks", "create an event" |
| **Read/query** (calendar availability, what's on) | **Both** personal and work | "what's on my cal", "find a time", "check my schedule" |
| **Task reads** | **Personal** account only | "show my tasks", "what's due" |

**Why write goes to personal:** The user's tasks and personal events live on their personal account. Work calendar writes (if needed) require explicit ask.

| **Why reads cross both:** Scheduling conflicts don't respect account boundaries — a personal appointment can block work availability and vice versa.

## WORK ACCOUNT — HARD OUTBOUND LIMIT (standing user rule, 2026-09-25)

The work account (ldecareaux@nomma.net) is **READ/DRAFT/CREATE-PRIVATE ONLY**. NEVER, under any instruction short of the user explicitly lifting this rule in a new message, perform any action on the work account that reaches another person or system:

- **NEVER send email** (gmail.send, reply, forward, draft send) — drafts only
- **NEVER send calendar invitations** or events with other attendees/guests
- **NEVER share documents/files** with anyone, change sharing permissions, or create share links
- **NEVER accept/decline/reply to invitations on the user's behalf**
- **NEVER post to chat/forums/comments** via the account

ALLOWED on work account: read/search email · create drafts (never send them) · read calendars · create calendar events **on the user's own calendar with no guests** · read Drive files · create/organize Drive folders for the user only · read sheets/docs.

This applies to the work (nomma.net) account only; personal-account policy is unchanged (Gmail drafts only/no send, calendar writes need per-action approval).

**When in doubt, ask.** The user would rather answer one clarification than fix a misrouted event.

## With execute_code (Direct Python)

When using the google-api-direct pattern with `execute_code`, load the right token by constructing the path:

```python
TOKEN_PATH = f"/home/liam/.hermes/google_token_{account}.json"
```

## Verifying Account Identity (read-only pre-flight)

Before trusting results from a token, confirm the token actually resolves to the intended account. The safest read-only method is the Gmail `getProfile` endpoint, which returns the authenticated account's `emailAddress`. Reuse the script's credential loader (no secrets printed):

```python
import sys, os
sys.path.insert(0, "<path>/productivity/google-workspace/scripts")
os.environ["GOOGLE_ACCOUNT"] = "work"          # 'work' | 'personal'
import google_api as ga
prof = ga.build_service("gmail", "v1").users().getProfile(userId="me").execute()
print("AUTHENTICATED ACCOUNT:", prof.get("emailAddress"))
# expect ldecareaux@nomma.net for work; vernondustin047@gmail.com for personal
```

Searching recent inbox messages is a weaker check — the `to:`/`from:` headers reflect the *mailing list*, not necessarily the mailbox the token grants. For a definitive identity check use `getProfile`. If it resolves to the wrong account, STOP and report the token is mis-wired; do not proceed with reads/writes.

### Identity check is a HARD WRITE GATE, not a pre-flight nicety

Any script that mutates (batchModify, label, delete) must assert the mailbox inside the script and `sys.exit()` on mismatch BEFORE the first mutating call. A print-and-continue identity announcement is worthless — the first batch can fire against the wrong account before anyone reads the line. Verified failure: a "mark all unread read" script checked and printed the mailbox while a batch loop kept writing, marking 736 personal-account messages read before the address mismatch was noticed.

```python
svc = build("gmail", "v1", credentials=creds)
addr = svc.users().getProfile(userId="me").execute()["emailAddress"]
if not addr.endswith("@nomma.net"):            # the expected work domain
    sys.exit(f"ABORT: unexpected account {addr}")
```

Load the token by ABSOLUTE path (`/home/liam/.hermes/google_token_work.json`), never via env-derived resolution, and read `scopes` from that same token file — see the scope pitfall in `google-api-direct`.

## Pitfalls

- **`--account` flag position** — `--account <label>` must precede the subcommand: `$GAPI --account work gmail search "..."`. It is parsed at the top level, so `... gmail search "..." --account work` fails with `unrecognized arguments: --account work`.
- **Label color not in list API** — `gmail labels`/`users().labels().list()` returns each label's `id`, `name`, `type` but NOT its color. To get a label's color (and for read-only label inventories / existence checks), call `svc.users().labels().get(userId="me", id=LABEL_ID).execute()` per label and read `color.backgroundColor` / `color.textColor`. Filter to user labels with `l.get("type") == "user"`.

- **Work account client secret location** — The work account (ldecareaux@nomma.net) uses Google Cloud project `eighth-logic-500215-j2`. Its OAuth client secret is at `/home/liam/Resource/Cred/ldecareaux.json`, NOT in the profile directory. Always copy it first before running auth commands for the work account.
- **Personal account client secret location** — The personal account (vernondustin047@gmail.com) uses Google Cloud project `effective-aria-486523-i5` (OAuth client `48244190451`). Its client secret is at the **global** Hermes home: `/home/liam/.hermes/google_client_secret.json`. The profile-level `google_client_secret.json` belongs to the work project, not personal. When re-authing personal scopes, set `SECRET_PATH` to the global path.
- **Work/school account blocked** — If the user gets "Access blocked: Your institution's admin needs to review" when authorizing, the OAuth app must be allowlisted in the Google Admin Console. See `references/admin-allowlist.md`.
- **HERMES_HOME mismatch / pre-exported env** — Inside a profile sandbox, `get_hermes_home()` resolves to the profile directory (e.g., `~/.hermes/profiles/orchestrator/`), not the global `~/.hermes/`. Token files must exist in BOTH locations, or use absolute paths like `/home/liam/.hermes/google_token_personal.json`. Worse: the shell may ALREADY export `HERMES_HOME` to another profile whose default token is a different account (e.g. a webui shell exporting `/home/hermeswebui/.hermes`, whose `google_token.json` is the personal account, while you intend work). `os.environ.setdefault("HERMES_HOME", ...)` KEEPS that pre-existing value — it only sets the var when absent — so a script that "sets" HERMES_HOME via setdefault still resolves tokens against the wrong profile. For any script that writes: force the env value outright or pass the absolute token path, and gate on `getProfile` identity.
- **Scope mismatch** — Both accounts must have been authorized with the same scopes. If you add a new API later, re-auth each account — see `references/custom-scope-reauth.md` for the clean standalone-script approach (avoids setup.py's `TOKEN_PATH` limitation entirely).
- **Account switching doesn't persist** — `--account` is per-command. You cannot set a persistent default; always pass it on each call.
- **Revoked refresh token** — `invalid_grant: Token has been expired or revoked` during `creds.refresh()` means the grant is dead server-side; a valid-looking `refresh_token` + `expiry` in the file proves nothing. No code path fixes this — the user must re-run OAuth consent (see `references/custom-scope-reauth.md` / `templates/reauth_custom_scopes.py`). Do not retry the refresh; report and offer re-auth steps.
- **Don't pass the client-secret JSON to `from_authorized_user_info()`** — the token file already embeds client_id/client_secret. Supplying the secret file as the second arg corrupts the scope set and refresh fails with `invalid_scope: ... invalid=[installed]`. One argument only.
- **Venv selection** — Always use `/home/liam/.hermes/venvs/google-workspace/bin/python3` to run scripts. System python may lack googleapiclient.
- **Token may be in another profile's directory** — Work/school tokens don't always live at `~/.hermes/google_token_work.json`. They may be stored under a different profile (e.g. `/home/liam/.hermes/profiles/office-productivity/google_token_personal.json`) — and the filename may be `google_token_personal.json` even though it's a work account. The underlying `google_api.py` script expects `google_token.json` by name.

  **Preferred: symlink + HERMES_HOME (keeps token refresh atomic, no stale copies)**
  1. Find the token: `search_files(pattern='google_token*', target='files', path='/home/liam/.hermes')`
  2. Identify the owning profile and exact filename
  3. Symlink so the script finds `google_token.json`:
     ```bash
     ln -sf /home/liam/.hermes/profiles/<profile>/google_token_personal.json \
            /home/liam/.hermes/profiles/<profile>/google_token.json
     ```
  4. Run with `HERMES_HOME` pointing to that profile:
     ```bash
     HERMES_HOME=/home/liam/.hermes/profiles/<profile> python3 .../google_api.py gmail search "query" --max 5
     ```

  **Fallback: copy to active profile (use when symlink is impractical)**
  1. `cp /path/to/found/token.json ~/.hermes/profiles/<active-profile>/google_token_work.json`
  2. Verify with: `$GAPI --account work gmail search "is:unread" --max 1`

  Do NOT conclude the token doesn't exist without searching all profiles first. The filename doesn't always match the account — a file named `google_token_personal.json` under an `office-productivity` profile may belong to the work account.
