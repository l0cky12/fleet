# PaperCut NG keystore property namespace (confirmed NG 25)

Authoritative source: PaperCut KB "SSL with Keystore Explorer"
https://www.papercut.com/kb/Main/SSLWithKeystoreExplorer/ (live, applies to NG & MF,
last updated 2026-04-13, covers NG 25).

## Confirmed NG 25 property keys (server.ssl.* family — NOT server.keystore.*)

```properties
# path relative to [install-path]/server/    (e.g. custom/papercut-tls.p12)
server.ssl.keystore=<relative path>
server.ssl.keystore-password=<keystore password>
server.ssl.key-password=<private-key password>
server.port.ssl=9191      # HTTPS web UI port (separate listener key, not keystore family)
```

- **There is NO documented `type`/`scheme` key** — keystore format/type is implied by the
  file (`.p12`/`.pfx`/`.ks`). Do not add `server.ssl.type` or `server.keystore.type`.
- `server.keystore.*` is the **pre-23.0 / MF-era** namespace. Shipping `server.keystore.*`
  against NG 23.0+ makes TLS fail to load silently — hard to diagnose.
- `key-password` takes the same vault-supplied value as `keystore-password` here because the
  PKCS#12 is built with a single passphrase for both store and key.

## How this surfaced
A user spec claimed NG uses `server.keystore.*`. A subagent (dispatched, then terminated)
researched official docs and contradicted it. Rather than silently ship either side, route a
read-only `deep-researcher` verification against current docs, present the verdict to the
user (the environment authority, here on NG 25.0.10), then apply the corrected namespace.
Lesson: a user's confident "fact" can be wrong for the exact in-use version — verify when a
reviewer contradicts it.
