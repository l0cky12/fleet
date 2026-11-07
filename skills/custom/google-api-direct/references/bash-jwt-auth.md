# Bash-based Google OAuth2 JWT Authentication for Service Accounts

Authenticate to any Google API from bash using a service account JSON key,
with no Python libraries, `gcloud`, or `gam`. Just `curl`, `jq`, and `openssl`.

Use this when the target server doesn't have the `googleapiclient` Python
package or you want a zero-Python-dependency script.

## JWT → Access Token Flow

### 1. Extract fields from the service account JSON

```bash
CLIENT_EMAIL=$(jq -r '.client_email' "$SERVICE_ACCOUNT_FILE")
PRIVATE_KEY=$(jq -r '.private_key' "$SERVICE_ACCOUNT_FILE")
```

### 2. Build the JWT claim set

```bash
NOW=$(date +%s)
EXP=$((NOW + 3600))  # token valid for 1 hour

JWT_HEADER='{"alg":"RS256","typ":"JWT"}'

# Google OAuth2 JWT claims
JWT_PAYLOAD=$(cat <<JWTEOF
{
  "iss": "${CLIENT_EMAIL}",
  "sub": "${DELEGATED_ADMIN}",
  "scope": "https://www.googleapis.com/auth/admin.directory.user.readonly",
  "aud": "https://oauth2.googleapis.com/token",
  "iat": ${NOW},
  "exp": ${EXP}
}
JWTEOF
)
```

- `iss` — the service account's `client_email`
- `sub` — the admin to impersonate (domain-wide delegation)
- `scope` — the API scope(s) you need
- `aud` — always `https://oauth2.googleapis.com/token`
- `iat` — current Unix timestamp
- `exp` — `iat + 3600` (max 3600 seconds for Google)

### 3. Base64url encode (URL-safe, no padding)

```bash
b64url() {
    printf '%s' "$1" | base64 -w0 | tr '+/' '-_' | tr -d '='
}

B64_HEADER=$(b64url "$JWT_HEADER")
B64_PAYLOAD=$(b64url "$JWT_PAYLOAD")
SIGNATURE_INPUT="${B64_HEADER}.${B64_PAYLOAD}"
```

### 4. Sign with RSA-SHA256

```bash
SIGNATURE=$(printf '%s' "$SIGNATURE_INPUT" \
    | openssl dgst -sha256 -sign <(jq -r '.private_key' "$SERVICE_ACCOUNT_FILE") \
    | base64 -w0 | tr '+/' '-_' | tr -d '=')

JWT="${SIGNATURE_INPUT}.${SIGNATURE}"
```

**Key detail:** The `-sign <(jq -r '.private_key' ...)` reads the RSA key from
the service account JSON via process substitution. Google service account keys
are PKCS#8 PEM format, which `openssl dgst -sign` accepts natively.

### 5. Exchange JWT for access token

```bash
ACCESS_TOKEN=$(curl -s -X POST "https://oauth2.googleapis.com/token" \
    -d "grant_type=urn:ietf:params:oauth:grant-type:jwt-bearer&assertion=${JWT}" \
    | jq -r '.access_token')
```

### 6. Use the token

```bash
curl -s -H "Authorization: Bearer ${ACCESS_TOKEN}" \
    "https://admin.googleapis.com/admin/directory/v1/users?domain=nomma.net&orgUnitPath=/Cadets"
```

## Token caching

Don't request a new token for every API call. Cache it:

```bash
# Cache check (reuse if more than 5 minutes from expiry)
if [ -n "$CACHED_TOKEN" ] && [ "$NOW" -lt $((CACHED_EXPIRY - 300)) ]; then
    printf '%s' "$CACHED_TOKEN"
    return 0
fi
# ... fetch new token ...
CACHED_TOKEN="$ACCESS_TOKEN"
CACHED_EXPIRY=$((NOW + 3600))
```

## Full example (get Google Directory users)

```bash
#!/usr/bin/env bash
set -euo pipefail

b64url() { printf '%s' "$1" | base64 -w0 | tr '+/' '-_' | tr -d '='; }

SERVICE_ACCOUNT_FILE="/etc/nomma/google-directory-reader.json"
DELEGATED_ADMIN="admin@nomma.net"
SCOPE="https://www.googleapis.com/auth/admin.directory.user.readonly"

NOW=$(date +%s)
CLIENT_EMAIL=$(jq -r '.client_email' "$SERVICE_ACCOUNT_FILE")

JWT_HEADER='{"alg":"RS256","typ":"JWT"}'
JWT_PAYLOAD=$(cat <<JWTEOF
{"iss":"${CLIENT_EMAIL}","sub":"${DELEGATED_ADMIN}","scope":"${SCOPE}","aud":"https://oauth2.googleapis.com/token","iat":${NOW},"exp":$((NOW+3600))}
JWTEOF
)

B64_HEADER=$(b64url "$JWT_HEADER")
B64_PAYLOAD=$(b64url "$JWT_PAYLOAD")
SIGNATURE_INPUT="${B64_HEADER}.${B64_PAYLOAD}"
SIGNATURE=$(printf '%s' "$SIGNATURE_INPUT" | openssl dgst -sha256 -sign <(jq -r '.private_key' "$SERVICE_ACCOUNT_FILE") | base64 -w0 | tr '+/' '-_' | tr -d '=')
JWT="${SIGNATURE_INPUT}.${SIGNATURE}"

TOKEN=$(curl -s -X POST "https://oauth2.googleapis.com/token" \
    -d "grant_type=urn:ietf:params:oauth:grant-type:jwt-bearer&assertion=${JWT}" \
    | jq -r '.access_token // empty')

[ -z "$TOKEN" ] && { echo "Auth failed" >&2; exit 1; }

curl -s -H "Authorization: Bearer ${TOKEN}" \
    "https://admin.googleapis.com/admin/directory/v1/users?domain=nomma.net&orgUnitPath=/Cadets&projection=full&maxResults=10" \
    | jq -r '.users[]? | "\(.primaryEmail) \(.name.fullName)"'
```

## Required Google Workspace setup

1. Create a service account in your Cloud project
2. Enable **Domain-wide delegation** on it
3. In Google Admin Console → Security → API controls → **Manage Domain Wide Delegation**
4. Add the service account's Client ID with the API scope(s) you need
5. Set `GOOGLE_DELEGATED_ADMIN` to a Workspace admin who can read the target data

## Required scopes per API

| API | Scope |
|---|---|
| Directory API — Users (read) | `https://www.googleapis.com/auth/admin.directory.user.readonly` |
| Directory API — ChromeOS devices (read) | `https://www.googleapis.com/auth/admin.directory.device.chromeos.readonly` |
| Directory API — Groups (read) | `https://www.googleapis.com/auth/admin.directory.group.readonly` |
| Directory API — Resources (read) | `https://www.googleapis.com/auth/admin.directory.resource.calendar.readonly` |

## Pitfalls

- **`openssl dgst -sign` needs the key on stdin or via `-keyfile`.** Process
  substitution (`<(...)`) is the cleanest approach for in-memory PEM from JSON.
  Don't write the private key to a temp file.
- **base64 on Linux** expects `-w0` (no line wrap). macOS uses `-b0` instead.
  For cross-platform, pipe through `tr -d '\n'` before the URL-safe transform.
- **Token max lifetime** is 3600 seconds. Google rejects JWT with `exp > 3600`.
- **Scope must be registered** in domain-wide delegation. If the token exchange
  succeeds but `curl` returns `403 insufficientPermissions`, add the missing
  scope in Google Admin Console.
- **Service account JSON must not be world-readable.** `chmod 600` it.
- **Debian 12+ ships openssl 3.x**, which works identically with the above.
  OpenSSL 1.x also works — the `dgst -sign` interface hasn't changed.