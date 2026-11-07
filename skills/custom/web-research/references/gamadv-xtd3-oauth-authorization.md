# GAMADV-XTD3 OAuth authorization reference

Use when answering GAMADV-XTD3 scope-selection questions from official sources only.

## Authoritative sources

- Authorization wiki: https://github.com/taers232c/GAMADV-XTD3/wiki/Authorization
- Repository / lifecycle note: https://github.com/taers232c/GAMADV-XTD3

The repository README states that GAMADV-XTD3 has been replaced by GAM7. Keep GAMADV-XTD3 and GAM7 syntax separate; do not silently substitute GAM7 instructions.

## Documented GAMADV-XTD3 behavior

The Authorization page documents:

```text
gam oauth|oauth2 create|request [<EmailAddress>]
gam oauth|oauth2 create|request [admin <EmailAddress>] [scopes <APIScopeURLList>]
gam oauth update [<EmailAddress>]
gam oauth update [admin <EmailAddress>]
```

- Omitting `scopes` opens GAM's terminal scope selector.
- `s` selects **all default scopes**, not every listed scope.
- `u` deselects all; `e` exits without authorization; `c` continues to OAuth.
- Individual numbered scopes can be selected; `r` and `a` apply where the scope supports read-only or action-only variants.
- The page explicitly warns: "if all scopes are selected, Google will probably generate an authorization error." Do not present an all-scopes switch as supported or advisable.
- `scopes <APIScopeURLList>` accepts an explicit set of scope URLs; it is not documented as accepting an `all` keyword.

## Browser and callback explanation

Scope selection occurs in GAM before it produces the Google authorization URL. The Google consent page approves the requested bundle; it is not GAM's scope-selection UI.

After consent, GAM completes the flow and writes `oauth2.txt`. If authorization is completed in a browser on another computer, its `127.0.0.1:8080` callback will fail after Allow; GAM instructs the operator to paste the resulting unreachable callback URL (only through `&scope`) into GAM's prompt.

## Safe version check

The selector's numbers and catalog can vary by installed GAMADV-XTD3 version. For a no-side-effect local syntax check, use the documented `gam help` and inspect the installed command documentation before starting `gam oauth create`; do not use an authorization-creating command merely as a help probe.

## Safety language

Treat default and especially individually added scopes as potentially high privilege. Recommend the minimum required API scopes, administrative approval, and no credential/token sharing. Do not run GAM, navigate a consent flow, or handle callback URLs in documentation-only work.
