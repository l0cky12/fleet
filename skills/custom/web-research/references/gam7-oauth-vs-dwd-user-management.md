# GAM7: OAuth client access vs service-account DWD for user management

Use for official-only GAM7 research involving a completed `oauth2.txt` authorization and failed `check serviceaccount` DWD checks.

## Evidence boundary

- GAM's Authorization wiki defines **Client** access as acting on its own behalf to manipulate domain objects (example: add a user), while **Service Account** access acts for a user's objects (examples: files and calendars). Do not equate the two paths.
- `gam <UserTypeEntity> check serviceaccount` checks Service Account/DWD access. A failed DWD scope check does not establish failure of the separate Client OAuth token in `oauth2.txt`.
- GAM source `buildGAPIObject()` normally obtains Client OAuth credentials; it matches an API's scopes against the scopes stored in the token. The Directory Users catalog entry is `https://www.googleapis.com/auth/admin.directory.user` and supports a read-only variant.

## Safe functional diagnostic

Do not execute in documentation-only work. When an authorized operator needs a minimal read-only test for one user:

```bash
gam info user <user@domain> quick fields primaryemail,fullname,suspended
```

`info user` is GAM's documented display command. `quick` avoids the extra alias, building, group, license, and schema lookups. A successful read proves only effective view access; it is not evidence that updates are permitted.

## Mutation gate

Changing attributes, suspending, and updating `primaryemail` are mutation operations. State that they require both:

1. the non-read-only Directory Users scope (`https://www.googleapis.com/auth/admin.directory.user`), not merely its readonly variant; and
2. applicable privileges of the OAuth-authorized Google Workspace admin/delegated-admin account.

Never infer either condition solely from creation of `oauth2.txt` or Service Account private-key authentication. Explicitly give a high-risk warning before suggesting mutation syntax.

## Official sources

- Authorization wiki: https://github.com/GAM-team/GAM/wiki/Authorization
- Service-account check: https://github.com/GAM-team/GAM/wiki/Authorization#full-service-account-access
- User commands: https://github.com/GAM-team/GAM/wiki/Users
- Client credential implementation: https://github.com/GAM-team/GAM/blob/main/src/gam/__init__.py#L4639-L4702
- Standard Client API builder: https://github.com/GAM-team/GAM/blob/main/src/gam/__init__.py#L5756-L5775
- Directory Users scope catalog: https://github.com/GAM-team/GAM/blob/main/src/gam/gamlib/glapi.py#L470-L473
