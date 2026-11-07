# PaperCut NG keystore config for HTTPS (server.properties)

Authoritative answer for enabling HTTPS against a certificate keystore on
PaperCut NG/MF (v23.0.0+ includes NG 25.0.x).

## Property keys (write in `[install-path]/server/server.properties`)
- `server.ssl.keystore=` — keystore path relative to `[install-path]/server/`
  (e.g. `custom/papercut-keystore.ks`). Include the file extension if it has one.
- `server.ssl.keystore-password=` — keystore (store) password
- `server.ssl.key-password=` — private-key password

There is **no** documented `type`/`scheme` key — the keystore format is implied
by the file. PKCS12 (`.pfx`/`.p12`) can be imported via Keystore Explorer and
served as a Java KeyStore `.ks`; the property names are identical either way.

Since NG/MF **23.0.0**, password values in server.properties are auto-encrypted
to `ENCRYPTED\:...` on service restart. Toggle off via advanced config
`encrypt.properties-files.enabled` (new passwords only; does NOT unscramble
already-encrypted ones). If passwords are lost, recreate the keystore.

## NOT the names for 23.0+
`server.keystore.path` / `server.keystore.password` / `server.keystore.type`
are NOT what current (23.0+/NG 25) docs use. A spec citing those is out of date.

## Source
- PaperCut KB "SSL with Keystore Explorer" / "Installing an SSL Certificate the
  Easy Way" — https://www.papercut.com/kb/Main/SSLWithKeystoreExplorer/
  Canonical URL verified live (HTTP 200), applies to PaperCut NG & MF,
  last updated 2026-04-13 (covers NG 25.0.x, released 2026-03-27).

## Doc-extraction caveat
The official HTML manual topics (e.g. `https://www.papercut.com/help/manuals/
ng-mf/common/https-secure-connections.html`, older `/support/resources/manuals/
ng-mf/common/topics/*.html` redirect there) are **JS-rendered shells** — curl
returns ~335KB of scripts with no topic body text. The KB page
(`papercut.com/kb/Main/...`) DOES serve full HTML article content, so for
config questions the KB is the reliable citable source, not the manual shell.
