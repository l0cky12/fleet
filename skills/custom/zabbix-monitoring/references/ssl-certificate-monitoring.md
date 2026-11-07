# SSL/TLS Certificate Expiry Monitoring - Design Reference

Decided with Liam 2026-09-01 for the NOMMA work Zabbix (server 10.1.2.61, Zabbix 7.4, repo github.com/l0cky12/NOMMA-ZABBIX, domain folder `SSL-Certificates/`).

## Scope decisions

- Target: NOMMA work Zabbix, all cert-holding hosts (PaperCut web, exacqVision, Snipe-IT/reverse proxies, DCs with LDAPS).
- NOT the homelab (10.2.1.0/24 is separate).
- Dual-layer: endpoint checks + certificate store scans. Both, because each catches what the other misses.

## Layer 1 - Endpoint checks

- Item: `web.certificate.get[<endpoint>]` (Zabbix Agent 2 built-in), endpoint = `host:port`.
- Host macro `{$TLS.ENDPOINTS}` holds the comma-separated endpoint list per host.
  Example: `papercut.nomma.tech:9192,localhost:636`.
- LLD discovery rule splits the macro into per-endpoint items; dependent item computes days-to-expiry.
- Advantages: no scripts, no credentials, checks the cert actually served. Safety net for everything in Layer 2.

## Layer 2 - Certificate store scans

- Windows: enumerate `Cert:\LocalMachine\My` only (PowerShell). Skip CurrentUser, CA, Root stores - hundreds of noise certs.
- Linux: PEM files under paths from `{$TLS.STORE.PATHS}` macro; exclude system root store (/etc/ssl/certs system entries).
- Script returns JSON; LLD creates per-cert days-to-expiry items keyed on cert fingerprint/thumbprint so renewals replace rather than duplicate.

### PKCS#12 / PFX keystores (PaperCut NG case)

- PaperCut NG 25.0.10 (Debian, /home/papercut/server) serves TLS from a PKCS#12 keystore:
  - Keystore: `/home/papercut/server/custom/papercut-tls.p12` (papercut:papercut, 600)
  - Config: `server.properties` key `server.ssl.keystore=custom/papercut-tls.p12` (path RELATIVE to /home/papercut/server/)
  - Served on HTTPS port 9192 as `papercut.nomma.tech`
  - `server.keystore.*` is the pre-23.0 namespace - NG 25.x uses `server.ssl.*` only
- Parsing a `.p12` requires the keystore password: `openssl pkcs12 -in <file> -nokeys -passin pass:$PASS -noout -dates`.
- Script reads password from a root-guarded env file (e.g. `/etc/zabbix/tls_check.env`, 600 root:zabbix) - NEVER hardcoded (Liam's standing rule for API tokens/credentials).
- If the env file is missing, skip `.p12` silently and rely on the endpoint check for that service. Never block the build on a keystore password.

## Severity ladder + email gate

| Days to expiry | Severity |
|---|---|
| <= 21 | Warning |
| <= 14 | Average |
| <= 7 | High |
| <= 3 or expired | Disaster |

- Email action fires on **High and Disaster only** (2-person IT dept; email on every rung = ignored noise).
- Warning/Average visible on dashboard only.

## Deliverables shape (NOMMA-ZABBIX domain pack)

```
SSL-Certificates/
├── Templates/    - one Zabbix 7.4 YAML template, deterministic UUIDv4, both LLD rules
├── Scripts/      - Windows PS 5.1 store scan + Linux bash store scan (.p12-aware)
├── Agents/       - UserParameter .conf files (Windows and Linux variants)
└── Docs/         - deployment + validation guide
```

- One template linked to all cert-holding hosts; per-host config is just the macros.
- Zabbix 7.4 pitfalls apply: value_type string names (CHAR not CHARACTER), quoted valuemap values, UUIDv4, template_groups uuid, recovery_mode NONE/RECOVERY_EXPRESSION/OK only.
