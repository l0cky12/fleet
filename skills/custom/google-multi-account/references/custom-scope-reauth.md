# Custom-Scope Google OAuth Re-Authorization

When the `setup.py` script's hardcoded `SCOPES` list doesn't match what you need — e.g. `calendar.readonly` instead of `calendar`, or dropping `gmail.send` — you cannot use `setup.py` directly.

This reference covers the **standalone script approach** for re-authorizing with a custom scope set.

## When to use this

- You need **narrower scopes** than the full set (read-only calendar, no gmail send, etc.)
- You're setting up a **work/school Google Workspace account** with a separate Google Cloud project
- The existing setup.py's `TOKEN_PATH` naming collision prevents multi-account token routing

## Prerequisites

- The `google_client_secret.json` for the target Google Cloud project
  - **Work account (nomma.net):** `/home/liam/Resource/Cred/ldecareaux.json`
  - **Personal account:** `/home/liam/.hermes/google_client_secret.json` (project `effective-aria-486523-i5`, client `48244190451`)
- `googleapiclient` and `google-auth-oauthlib` installed (venv at `/home/liam/.hermes/venvs/google-workspace/bin/python3`)

## Procedure

### 1. Use the template

Copy `templates/reauth_custom_scopes.py` from this skill directory, then edit `SCOPES` and `TOKEN_PATH` to match your target.

Example for work account with read-only calendar and no gmail send:

```python
TOKEN_PATH = HERMES_HOME / "google_token_work.json"
SCOPES = [
    "https://www.googleapis.com/auth/calendar.readonly",
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/documents",
]
```

### 2. Point the script at the right client secret

**Work account (nomma.net):** The OAuth client secret is at `/home/liam/Resource/Cred/ldecareaux.json`. Prefer setting the copied script's `SECRET_PATH` directly to that absolute path rather than copying a client-secret file into the Hermes profile. Keep the client-secret file private and outside source control.

**Personal account (vernondustin047@gmail.com):** Uses Google Cloud project `effective-aria-486523-i5` (OAuth client `48244190451`). The client secret is at the **global** Hermes home: `/home/liam/.hermes/google_client_secret.json`. Do NOT use the profile-level `google_client_secret.json` — that belongs to the work project (`eighth-logic-500215-j2`). Set the script's `SECRET_PATH` to the global path.

### 3. Back up the old token; do not revoke first

Before starting the new authorization flow, make an owner-only backup of the target token. Configure the script to overwrite only the intended account-specific token path after a successful exchange.

Do **not** invoke `reauth_script.py revoke` as preparation: it deletes the local token even if remote revocation fails, eliminating a rollback path if the consent flow or exchange is blocked. Keep the backup until the new token's account, exact scopes, and `0600` permissions have been verified.

### 4. Generate the auth URL

```bash
python3 reauth_script.py auth-url
```

Send the URL to the user. They must sign in with the **correct account** for this token.

### 5. User authorizes — handle blocking errors

| Error | Cause | Fix |
|---|---|---|
| `access_not_configured` (400) | OAuth client not allowlisted for Workspace domain | Add client ID in [Google Admin Console](https://admin.google.com) → Security → API controls → Manage Google Workspace Client Access, OR go to [OAuth consent screen](https://console.cloud.google.com/auth/audience) and add user as test user |
| `deleted_client` (401) | OAuth client was deleted in Cloud Console | User recreates it: [APIs & Credentials](https://console.cloud.google.com/apis/credentials) → Create Credentials → OAuth 2.0 Client ID → Desktop app. Then update the client_secret and retry |

For the work account, the Google Cloud project is `eighth-logic-500215-j2`.

### 6. Exchange the code

User pastes the redirect URL. Run:

```bash
python3 reauth_script.py exchange "http://localhost/?code=4/0A..."
```

### 7. Verify

```bash
python3 -c "
import json
with open('/home/liam/.hermes/profiles/orchestrator/google_token_work.json') as f:
    d = json.load(f)
print('Scopes:')
for s in d.get('scopes', []):
    print(f'  {s}')
"
```

## Pitfalls

- **Setup.py naming collision** — `setup.py` defines `TOKEN_PATH` as a module-level `Path` constant AND as a function. The constant wins, so the `GOOGLE_ACCOUNT` env var workaround does NOT affect where tokens are saved/read. Use the standalone script instead.
- **Cross-profile soft guard** — Editing `setup.py` to patch its `SCOPES` temporarily requires `cross_profile=True` on the `patch()` call, because the script lives under the `default` profile's skills directory.
- **Restore setup.py** — If you patch `setup.py`, revert after auth is complete.
- **Fresh client = no test users** — Newly created OAuth clients start in Testing mode. The user's email must be added as a test user on the OAuth consent screen before the consent flow works.
- **Consent screen shows requested scopes** — The user should verify the scopes match the intended set. They can uncheck individual scopes before approving.