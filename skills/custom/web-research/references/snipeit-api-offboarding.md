# Snipe-IT API setup for guarded user offboarding

Use for read-only documentation-backed guidance when a script must look up Snipe-IT users by email and later delete a confirmed user.

## Official references

- API overview: https://snipe-it.readme.io/reference/api-overview
- Generate API tokens: https://snipe-it.readme.io/reference/generating-api-tokens
- Users collection: https://snipe-it.readme.io/reference/users
- Delete a user: https://snipe-it.readme.io/reference/usersid-1
- Restore soft-deleted user: https://snipe-it.readme.io/reference/users-restore
- Current authenticated user: https://snipe-it.readme.io/reference/usersme

## Verified setup facts

- API root is `<instance-base-url>/api/v1`; normalize a configured base URL before appending `/api/v1`.
- Authentication is bearer-token based: `Authorization: Bearer <token>`.
- An API key is associated with the Snipe-IT user that generated it (Account menu -> Manage API Keys). Use a dedicated automation account instead of a personal administrator account.
- `GET /users/me` is a safe authenticated identity check.
- `GET /users` documents `email`, `limit`, `offset`, `deleted`, and `all` query parameters. Do not assume the server's `email` search is exact: treat results as candidates and compare the returned email locally before selecting an ID.
- The deletion route is `DELETE /users/{id}`, where `id` is numeric. Snipe-IT separately documents `POST /users/{id}/restore`, indicating a soft-delete/restore workflow, but deletion remains operationally destructive.

## Safe script pattern

1. Take only `OFFBOARD_SNIPEIT_BASE_URL` and `OFFBOARD_SNIPEIT_TOKEN` from environment/secret injection. Never hard-code, print, commit, or enable shell tracing around the token.
2. Confirm both variables are nonempty before any request.
3. In dry-run/mock development, make no live requests or DELETE calls.
4. For a live, separately approved operation: URL-encode the source email, query `GET /users?email=<encoded>&limit=2`, and require exactly one response whose returned `email` exactly matches the requested original email under the documented comparison policy and has a numeric ID.
5. Revalidate the selected user if supported, then issue `DELETE /users/{id}` only after the script's existing explicit apply/confirmation gate. Record email and numeric ID only; never record the bearer token.
6. If no unique exact match, malformed response, checked-out asset constraint, or ambiguous state occurs, mark manual review and do not delete assets/checkouts or make compensating changes.

## Limits

The exact Snipe-IT permissions needed for list/delete are deployment- and version-specific; the API pages do not provide a per-endpoint OAuth-scope matrix. Test with a dedicated least-privilege automation account using mock/read-only checks first.
