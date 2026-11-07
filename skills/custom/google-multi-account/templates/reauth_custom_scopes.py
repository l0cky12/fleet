#!/usr/bin/env python3
"""
Custom-scope Google OAuth re-authorization script.

Use this instead of setup.py when you need a different scope set than
the hardcoded defaults (e.g. calendar.readonly instead of calendar).

Usage:
    python3 reauth_custom_scopes.py revoke         # Drop old token
    python3 reauth_custom_scopes.py auth-url       # Generate auth URL
    python3 reauth_custom_scopes.py exchange CODE  # Exchange code for token

Customize the SCOPES list and TOKEN_PATH below before running.
"""

import json, os, sys, urllib.request
from pathlib import Path

# ─── CONFIGURE THESE ──────────────────────────────────────────────────

HERMES_HOME = Path("/home/liam/.hermes/profiles/orchestrator")
TOKEN_PATH = HERMES_HOME / "google_token_work.json"          # ← Change for account label
SECRET_PATH = HERMES_HOME / "google_client_secret.json"
PENDING_PATH = HERMES_HOME / "google_oauth_pending.json"
REDIRECT_URI = "http://localhost"
# ⚠️  MUST match what's registered in Google Cloud Console for this OAuth client.
#     Check the client_secret JSON's "redirect_uris" array. Common values:
#       "http://localhost"          (no port — work/professional projects)
#       "http://localhost:1"        (with port — older personal projects)
#     If the auth URL generates but the code exchange fails with
#     "invalid_grant: code_verifier or verifier is not needed", it's
#     almost always a redirect_uri mismatch between this script and
#     the client's registered URIs.

# Only the scopes listed here will be requested in the consent screen.
SCOPES = [
    "https://www.googleapis.com/auth/calendar.readonly",
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/documents",
]

# ─── END CONFIGURATION ────────────────────────────────────────────────

action = sys.argv[1] if len(sys.argv) > 1 else "help"

if action == "revoke":
    if not TOKEN_PATH.exists():
        print("No token to revoke.")
        sys.exit(0)
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    try:
        creds = Credentials.from_authorized_user_file(str(TOKEN_PATH), SCOPES)
        if creds.expired and creds.refresh_token:
            creds.refresh(Request())
        if creds.token:
            req = urllib.request.Request(
                f"https://oauth2.googleapis.com/revoke?token={creds.token}",
                method="POST",
                headers={"Content-Type": "application/x-www-form-urlencoded"},
            )
            urllib.request.urlopen(req, timeout=15)
            print("Token revoked with Google.")
    except Exception as e:
        print(f"Remote revocation (may be normal if scopes changed): {e}")
    TOKEN_PATH.unlink(missing_ok=True)
    PENDING_PATH.unlink(missing_ok=True)
    print(f"Deleted {TOKEN_PATH}")
    sys.exit(0)

elif action == "auth-url":
    from google_auth_oauthlib.flow import Flow
    flow = Flow.from_client_secrets_file(
        str(SECRET_PATH), scopes=SCOPES, redirect_uri=REDIRECT_URI,
        autogenerate_code_verifier=True,
    )
    auth_url, state = flow.authorization_url(access_type="offline", prompt="consent")
    PENDING_PATH.write_text(json.dumps({
        "state": state,
        "code_verifier": flow.code_verifier,
        "redirect_uri": REDIRECT_URI,
    }, indent=2))
    print(auth_url)
    sys.exit(0)

elif action == "exchange":
    code = sys.argv[2] if len(sys.argv) > 2 else ""
    if not code:
        print("Usage: reauth_custom_scopes.py exchange CODE")
        sys.exit(1)
    if not PENDING_PATH.exists():
        print("No pending OAuth session. Run 'auth-url' first.")
        sys.exit(1)

    from urllib.parse import parse_qs, urlparse
    from google_auth_oauthlib.flow import Flow

    pending = json.loads(PENDING_PATH.read_text())
    os.environ["OAUTHLIB_RELAX_TOKEN_SCOPE"] = "1"

    if code.startswith("http"):
        params = parse_qs(urlparse(code).query)
        code = params.get("code", [""])[0]
        granted = (params.get("scope") or [""])[0].strip().split()
    else:
        granted = list(SCOPES)

    flow = Flow.from_client_secrets_file(
        str(SECRET_PATH), scopes=granted,
        redirect_uri=pending.get("redirect_uri", REDIRECT_URI),
        state=pending["state"],
        code_verifier=pending["code_verifier"],
    )
    flow.fetch_token(code=code)

    creds = flow.credentials
    actual = list(creds.granted_scopes) if hasattr(creds, "granted_scopes") and creds.granted_scopes else granted
    payload = json.loads(creds.to_json())
    payload["scopes"] = actual
    payload["type"] = "authorized_user"

    TOKEN_PATH.write_text(json.dumps(payload, indent=2))
    PENDING_PATH.unlink(missing_ok=True)

    print(f"OK: Authenticated. Token saved to {TOKEN_PATH}")
    print(f"Scopes granted ({len(actual)}):")
    for s in actual:
        short = s.replace("https://www.googleapis.com/auth/", "")
        print(f"  - {short}")
    sys.exit(0)

else:
    print("Usage: reauth_custom_scopes.py revoke | auth-url | exchange CODE")
    sys.exit(1)