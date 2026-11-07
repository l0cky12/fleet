# Action1 REST API — Endpoint Data from Linux/macOS

## Contract — VERIFIED 2026-10-09 against official OpenAPI 3.1.0 spec at https://app.action1.com/apidocs

- **Base URL:** `https://app.action1.com/api/3.0` (regional: `app.na-2` / `app.eu` / `app.uk` / `app.au`). NOT `<tenant>.action1.com/api/v1`.
- **Auth:** OAuth2 client credentials. `POST {base}/oauth2/token` JSON `{client_id, client_secret}` → `{access_token (JWT), refresh_token, expires_in:3600, token_type:"Bearer"}`. Bearer token on all calls. Refresh: same path, `{client_id, refresh_token, grant_type:"refresh_token"}`.
- **Endpoints list:** `GET {base}/endpoints/managed/all` ('all' = every org the credential can access; orgs via `GET /organizations`).
- **Pagination:** `limit` + `from` (0-based offset). Response `ResultPage`: `{items, total_items, limit, next_page (relative URI, absent on last page), prev_page, type}`.
- **`fields` param:** enum is ONLY `*`, `missing_updates`, `vulnerabilities` — NOT a comma-separated field list.
- **Endpoint object native fields:** `name`, `device_name`, `serial`, `user` (current logged-on user OR last interactively logged-on user — does NOT go empty when no console session), `manufacturer`, `OS`, `agent_version`, `last_seen`, `address`, `MAC`, `platform`, `organization_id`.
- **Rate limiting:** no published numbers; 429 with `Retry-After` header (integer seconds) — honor it.
- **Credentials:** console → API Credentials page (client_id like `api-key-<uuid>@action1.com`). Role of the backing API user scopes the key; a viewer-role API user = read-only.
- **Lazy path:** official `PSAction1` module (PSGallery, v1.10.16) wraps all of this — `Get-Action1Endpoints`, `Set-Action1Region`, `Set-Action1Credentials`. Prefer the module over hand-rolled REST.

## Existing implementation

`/home/liam/Projects/action1-scripts/get-endpoint-inventory.ps1` — thin PSAction1 wrapper exporting hostname/serial/user/manufacturer/OS/last_seen/agent_version to CSV. Credentials from `ACTION1_CLIENT_ID` / `ACTION1_CLIENT_SECRET` env vars. Test harness: `test-get-endpoint-inventory.ps1` (15 checks, parser + stubbed module + shimmed real module incl. 429 retry).

## Module-internals gotcha

`Set-Action1DefaultOrg` cannot resolve the literal `'all'` org (it GETs `/organizations/{id}`). The script works around it by writing the module's script-scope vars (`$script:Action1_Default_Org_Id`, `$script:Action1_Default_Org_Name`) directly — pinned to PSAction1 1.10.16 internals; re-check on module major upgrade.

## Pitfalls

- `serial` may be `"To be filled by O.E.M."` on white-box PCs; VMs report synthetic serials.
- PSAction1's 429 handler reads `retry_after` from the response BODY, not the header; falls back to exponential backoff when absent.
- Site docs at action1.com block plain curl (403) — send browser User-Agent.
- Which regional host the tenant is pinned to must be confirmed at runtime with a real token call.

## Old contract (FALSIFIED — kept so it doesn't get re-suggested)

~~`https://<tenant>.action1.com/api/v1/endpoints?fields=hostname,serial_number,user_account&page=N&per_page=100` with raw bearer API key~~ — wrong base, wrong auth scheme, wrong pagination, wrong fields param, wrong user-account-empty claim.
