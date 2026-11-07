# code-server Docker Deploy

Deploy codercom/code-server (browser-based VS Code) on a Linux host via Docker Compose.

## Compose file pattern

```yaml
services:
  code-server:
    image: codercom/code-server:latest
    container_name: code-server
    restart: unless-stopped
    environment:
      - PASSWORD=${CODE_SERVER_PASSWORD}
      - TZ=America/Chicago
    ports:
      - "HOST_PORT:8080"
    volumes:
      - code-server-home:/home/coder
      - /path/to/projects:/home/coder/projects:ro
      - code-server-config:/home/coder/.config

volumes:
  code-server-home:
  code-server-config:
```

## Volume ownership (critical)

code-server runs as UID 1000 (`coder`). Fresh Docker volumes are root-owned (`UID 0`), so the first container start fails with:

```
error EACCES: permission denied, mkdir '/home/coder/.config/code-server'
```

**Fix**: Pre-create volumes and chown them to 1000:1000 before the first run:

```bash
docker compose down  # remove any failed container
for v in code-server-home code-server-config; do
  docker volume create code-server_$v > /dev/null
  docker run --rm -v code-server_$v:/d alpine chown -R 1000:1000 /d
done
docker compose up -d
```

## Password via `.env`

Create `.env` alongside compose.yml:

```bash
CODE_SERVER_PASSWORD=$$argon2id$$v=19$$m=4096,t=3,p=1$$SALT$$HASH
```

**The `$$` is required** — Docker Compose treats single `$` as variable interpolation. Each `$$` becomes a literal `$` in the container environment.

To generate an argon2 hash for the password:

```bash
docker run --rm codercom/code-server:latest code-server --hash-password 'your-password'
```

## Verification

```bash
# Check container logs for the ready signal
docker logs code-server 2>&1 | grep -iE 'listening|password'

# Expected:
#   info  HTTP server listening on http://0.0.0.0:8080/
#   info      - Using password from $PASSWORD

# Test login via curl
curl -s -i -c /tmp/cs.jar -d 'password=YOUR_PASSWORD' http://localhost:HOST_PORT/login | grep -iE 'HTTP|set-cookie'
# Expected: HTTP/1.1 200 OK + Set-Cookie header (session cookie)

curl -s -b /tmp/cs.jar -o /dev/null -w 'HTTP %{http_code}\n' http://localhost:HOST_PORT/
# Expected: HTTP 200 (app page)
```

## Port conflicts

Default port is 8080 (container) → 8080 (host). If 8080 is taken, pick a free port in the 8080–8099 range. See `references/port-conflict-resolution.md`.