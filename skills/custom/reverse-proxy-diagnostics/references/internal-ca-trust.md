# Trusting internal / self-signed CAs on Linux clients

## When this applies

Browser shows `ERR_CERT_AUTHORITY_INVALID` (or `SEC_ERROR_UNKNOWN_ISSUER` on Firefox).
You've confirmed the cert's domain matches and the cert is valid -- the issuer is just not
trusted by the client. Common causes:

- **Caddy `tls internal`** -- Caddy generates its own CA (most common in this environment)
- Self-signed cert created with `openssl req -x509`
- Internal ADCS-issued cert whose root has not been distributed to all clients

## Step 1 -- Identify the issuing CA

From a machine that can reach the server:

```bash
echo | openssl s_client -connect it.nomma.tech:443 -servername it.nomma.tech 2>/dev/null \
  | openssl x509 -noout -issuer
```

Caddy's internal CA shows as:
`issuer=C = Local, O = Caddy Local Authority, CN = Caddy Local Authority - 2026 ECC Root`
(year component varies by re-issue date).

## Step 2 -- Extract the root CA (Caddy `tls internal`)

From the host running the Caddy container:

```bash
docker exec $(docker ps -qf name=caddy) cat /data/caddy/pki/authorities/local/root.crt > caddy-root.crt
```

The path is inside Caddy's data volume at `/data/caddy/pki/authorities/local/root.crt`,
NOT under `/etc/caddy/`.

### If you cannot scp the file

The root CA is a short PEM (~600 bytes). Read it and paste the text directly
into the client's terminal:

```bash
# on the container host
docker exec $(docker ps -qf name=caddy) cat /data/caddy/pki/authorities/local/root.crt
# copy the output, then on the client:
cat > caddy-root.crt   # paste cert text, then Ctrl-D
```

Verify the fingerprint matches.

## Step 3 -- Install the CA on the client

### Arch Linux (system-wide, via pki/trust)

```bash
sudo cp caddy-root.crt /etc/ca-certificates/trust-source/anchors/caddy-local.crt
sudo trust extract-compat
```

### Debian / Ubuntu

```bash
sudo cp caddy-root.crt /usr/local/share/ca-certificates/caddy-local.crt
sudo update-ca-certificates
```

### Verify the trust store

```bash
# fingerprint should match the extracted cert
openssl x509 -in /etc/ca-certificates/trust-source/anchors/caddy-local.crt -noout -fingerprint -sha256

# curl can now connect without -k
curl -sI https://it.nomma.tech | head -3
```

Expect `HTTP/2 200` or similar -- no SSL errors.

## Step 4 -- Restart the browser

Close ALL browser windows, then kill the process. Simply closing the window is
not enough -- browsers cache cert errors per session and only re-check on a fresh process.
Chrome: `chrome://restart` triggers a clean restart.

## Pitfalls

- **Container name varies.** It is not always `caddy` -- check with
  `docker ps --filter "ancestor=caddy" --format "{{.Names}}"`. In compose stacks it may be
  `nomma-it-app-caddy-1` or similar.
- **Browser cache.** Chrome/Chromium especially caches the error until process restart.
  `chrome://restart` triggers a clean restart. Firefox uses its own cert store (not system
  trust) unless `security.enterprise_roots.enabled` is `true` -- check `about:config`.
- **`curl` works but browser does not.** Likely browser cache. Or Firefox using its own
  store. Or `update-ca-certificates` did not take effect -- try
  `sudo update-ca-certificates --fresh` on Debian or `sudo trust extract-compat --force` on
  Arch.
- **`tls internal` vs `tls self_signed`.** `tls internal` uses a cascaded CA (one root,
  many per-cert sub-CAs). You only need the root; Caddy handles the intermediate
  automatically. `tls self_signed` generates a single self-signed cert each restart --
  different fingerprint every time. Do not bother trusting that one; use `tls internal`
  instead.

## Browser-specific notes

| Browser | Trust store | Notes |
|---------|-------------|-------|
| Chromium | System trust (modern) | Pre-2020 used NSS db at `~/.pki/nssdb`; modern reads `/etc/ca-certificates`. Full restart required. |
| Firefox | Own NSS db (default) or system trust | `about:config` -> `security.enterprise_roots.enabled` = `true` reads system CA store. Default is false. |
| curl | System trust via OpenSSL | Works immediately after `update-ca-certificates` / `trust extract-compat`. |
| Node.js | System trust (via `--use-openssl-ca`) or `NODE_EXTRA_CA_CERTS` | Node 7+ uses system store by default. |

## Quick reference commands

```bash
# Check what CA the server is using
echo | openssl s_client -connect it.nomma.tech:443 -servername it.nomma.tech 2>/dev/null | openssl x509 -noout -issuer

# Verify installed cert is in the system store
trust list --filter "caddy" 2>/dev/null || grep -l "caddy" /etc/ca-certificates/extracted/* 2>/dev/null

# Quick connect test after trust install
curl -sI https://it.nomma.tech 2>&1 | head -3
```