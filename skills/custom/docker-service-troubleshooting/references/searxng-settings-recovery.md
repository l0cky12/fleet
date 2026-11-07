# SearXNG Settings Recovery — Full Walkthrough

Complete walkthrough of fixing a broken SearXNG Docker deployment on Debian.

## Problem Summary

SearXNG container on `10.2.1.128` failed to boot:
- `UNKNOWN:UNKNOWN` ownership on `/etc/searxng` and `/var/cache/searxng`
- `Error: server.secret_key is not set. Use "ultrasecretkey" only for testing.`
- Engine load errors: `seekr.py`, `stract`, `svgrepo` — files not found in current image
- Brave/DDG/Startpage/Yahoo blocked or CAPTCHA'd

## Root Causes

1. **Nested config directory**: `~/docker/config/config/settings.yml` (two levels) — the inner `config/` was from a previous copy, so the compose volume mount pointed at the outer `./config:/etc/searxng` which was empty or wrong.
2. **Duplicate `secret_key`**: Real key on line 82 overwritten by `ultrasecretkey` on line 99 (YAML last-key-wins).
3. **Stale engine config**: settings.yml from April — referenced engines (`seekr`, `stract`, `svgrepo`) removed from later images.
4. **No SSH key**: Agent had no authorized key on the remote host.

## Step-by-Step Fix

### 1. Bootstrap SSH access

```bash
ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519_home -N ""
ssh-copy-id -i ~/.ssh/id_ed25519_home.pub liam@10.2.1.128
ssh -i ~/.ssh/id_ed25519_home liam@10.2.1.128
```

### 2. Determine the compose project and config structure

```bash
ls -la ~/docker/config/
# Found: config/ (inner dir), settings.yml, settings.yml.new
```

### 3. Extract fresh config from the running image

```bash
IMG=$(grep -A2 "image:" ~/docker/docker-compose.yml | grep searxng | head -1 | awk '{print $2}')
echo "$IMG"  # searxng/searxng:latest
docker run --rm "$IMG" cat /etc/searxng/settings.yml > ~/docker/config/settings.yml.new
```

### 4. Extract the existing secret_key

```bash
SECRET=$(grep -m1 'secret_key' ~/docker/config/settings.yml.old | awk '{print $2}' | tr -d '"')
echo "$SECRET"
```

### 5. Inject new config and key via alpine sidecar

```bash
docker run --rm searxng/searxng:latest id searxng  # -> uid=977(searxng) gid=977(searxng)

docker run --rm \
  -v ~/docker/config:/cfg \
  -v ~/docker/config/settings.yml.new:/new:ro \
  alpine sh -c "
    cp /new /cfg/settings.yml
    chown 977:977 /cfg/settings.yml"

sed -i "s|ultrasecretkey|$SECRET|g" ~/docker/config/settings.yml
```

### 6. Fix cache dir permissions

```bash
docker run --rm -v ~/docker/searxng-data:/data alpine sh -c "chown -R 977:977 /data"
```

### 7. Restart and verify

```bash
docker restart searxng
sleep 10
docker logs searxng --since 30s 2>&1 | tail -20
curl -s -o /dev/null -w "%{http_code}" http://localhost:8888/
```

### 8. Disable blocked search engines

Use Python on the host to edit YAML (avoids sed quoting issues through SSH):

```bash
cat > /tmp/disable_engines.py << 'EOF'
import re
lines = open('/tmp/settings.yml.bak').read().split('\n')
targets = {'brave', 'duckduckgo', 'yahoo', 'mojeek'}
# Pass 1: fix false -> true
current = None
for i, line in enumerate(lines):
    m = re.match(r'^  - name: (\S+)$', line)
    if m: current = m.group(1)
    if current in targets and re.match(r'^    disabled: false\s*$', line):
        lines[i] = line.replace('false', 'true')
# Pass 2: add disabled: true to blocks that lack it
res, current, added = [], None, False
for line in lines:
    m = re.match(r'^  - name: (\S+)$', line)
    if m:
        if current in targets and not added:
            res.append('    disabled: true')
        current, added = m.group(1), False
    if current in targets and 'disabled:' in line:
        added = True
    res.append(line)
if current in targets and not added:
    res.append('    disabled: true')
open('/tmp/settings_new.yml', 'w').write('\n'.join(lines))
EOF
```

Then inject via alpine sidecar (see SKILL.md Phase 4).

### 9. Test engine health (with cooldown)

```bash
for E in google bing qwant; do
  N=$(curl -s -A "Mozilla/5.0" "http://localhost:8888/search?q=linux&engines=$E" | grep -cE "<article")
  echo "$E: $N results"
  sleep 3
done
```

## Key Lessons Matrix

| Problem | Diagnosis | Fix |
|---------|-----------|-----|
| Nested config dirs | `tree` or `ls -la` the mount target | Flatten directory structure |
| Stale engine references | Log shows `FileNotFoundError` for `.py` files | Extract config from the exact same image tag |
| Duplicate YAML key | `grep -n key config` shows two entries | Remove/merge the second one |
| UNKNOWN:UNKNOWN ownership | Permission warning at startup | Fix with alpine sidecar + service UID |
| Engine CAPTCHA/429 on new deploy | Earlier broken requests poisoned IP | Wait 60-120s cooldown, then test |
| Rapid API calls trigger blocks | Loop testing from same host | Add `sleep 3` between test calls |

## Egress IP Diagnosis

When engines block/CAPTCHA, check the server's egress IP:

```bash
docker exec searxng curl -s ifconfig.me
curl -s ifconfig.me  # from the host
```

Check reverse DNS:
```bash
dig +short -x <IP>
# Residential example: lightspeed.sbcglobal.net = AT&T residential
```

A residential IP is not the problem — the issue is anonymous HTML requests triggering anti-bot. Disable the problematic engines rather than pursuing proxy solutions for a residential IP.