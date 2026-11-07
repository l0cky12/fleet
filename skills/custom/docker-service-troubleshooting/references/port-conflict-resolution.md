# Port Conflict Resolution

When a Docker service's default port is taken, discover what's on it and find the next free slot.

## Workflow

### 1. Confirm the conflict

```bash
# Check what's actually listening on the default port
ss -tlnp | grep ':PORT\b'
docker ps --format '{{.Names}} {{.Ports}}' | grep PORT
```

### 2. Scan the port range for the next free slot

The fastest approach: probe a short candidate range, pick the first free one.

```bash
# Check a small range (e.g. default +5)
for p in {PORT..PORT+5}; do
  if ! ss -tlnH | grep -qE ":$p\b"; then
    echo "$p is free"
    break
  fi
done
```

Alternatively, when many ports are in use (dense homelab), scan a broader range:

```bash
for p in {8001..8100}; do
  if ! (docker ps --format '{{.Ports}}' | grep -q ":$p->" || ss -tlnH | grep -qE ":$p\b"); then
    echo "$p"
    break
  fi
done
```

Check BOTH `docker ps` AND `ss` — Docker port publishing is visible in `ss` while the container is up, but `docker ps` also shows ports from stopped containers that may be re-assigned on restart.

### 3. Update compose and re-create

```bash
# Edit ports: "NEW_PORT:CONTAINER_PORT" in compose.yml
docker compose up -d
```

The container port (`CONTAINER_PORT`) stays the same — only the host-side published port changes.

### 4. Verify

```bash
sleep 5
curl -s -o /dev/null -w 'HTTP %{http_code}\n' http://localhost:NEW_PORT/
```

## Common pitfalls

- **`ss` shows ports from Docker-proxied containers** — this is correct, they count as taken. Don't try to publish to a port already held by Docker-proxy.
- **Stopped containers still hold port mapping in compose state.** If the conflict is another compose service (stopped or running), the simplest fix is choosing a different published port rather than stopping the other service.
- **Sequential fallback is better than random.** Homelab environments typically allocate ports sequentially (8080–8099, 3000–3010). Scanning sequentially finds the logical next available port.