# Hermes WebUI Permission Troubleshooting

Commands used to diagnose the WebUI container's filesystem access from the Hermes orchestrator session on 2026-07-29.

## Quick sanity check

```bash
# 1. Container running?
docker ps --filter name=hermes-webui --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"

# 2. What's mounted?
docker inspect hermes-webui-hermes-webui-1 --format '{{json .Mounts}}' | python3 -m json.tool

# 3. Runtime user UID/GID
docker exec hermes-webui-hermes-webui-1 su -c "id" hermeswebui

# 4. Can she write?
docker exec hermes-webui-hermes-webui-1 sh -c \
  "runuser -u hermeswebui -- sh -c 'touch /workspace/.perm-test && rm /workspace/.perm-test && echo WRITE_OK || echo WRITE_FAIL'"
```

## UID mapping deep dive

```bash
# Check if inside an unprivileged LXC
cat /proc/self/uid_map
# Unprivileged: 0 100000 65536  →  subuid mapping, container uid=1000 → host uid=101000
# Privileged:   0 0 4294967295   →  direct mapping, container uid=0 → host uid=0

# Check actual effective UID inside container
docker exec hermes-webui-hermes-webui-1 sh -c \
  "runuser -u hermeswebui -- sh -c 'cat /proc/self/status | grep -E \"^Uid:|^Gid:|^Groups:\"'"

# Check directory ownership from inside container
docker exec hermes-webui-hermes-webui-1 su -c "stat -c '%a %u %g %n' /workspace" hermeswebui
```

## Common failure modes

| Symptom | Likely cause | Fix |
|---------|-------------|-----|
| `Permission denied` on `/workspace` root | Home dir mode 0700, container user is not the owner | Check uid_map; ensure subuid mapping is consistent |
| `touch` fails as hermeswebui but succeeds as root | UID mismatch on bind mount | Verify `docker exec ... id` shows expected uid=1000 |
| Workspace browser shows empty | Wrong `HERMES_WEBUI_DEFAULT_WORKSPACE` | Set to `/workspace` in .env or compose env |
| Can read but not write | Bind mount is `:ro` | Check `"Mode":"rw"` in docker inspect mounts |
| Files show wrong owner inside container | UID/GID not auto-detected | Set `WANTED_UID` and `WANTED_GID` in .env explicitly |

## Test file access by path

```bash
# Common paths to verify
for path in "/workspace/My Vault" "/workspace/Projects" "/workspace/Resource" "/workspace/.hermes"; do
  docker exec hermes-webui-hermes-webui-1 sh -c \
    "runuser -u hermeswebui -- sh -c 'ls -la \"$path\" 2>&1 | head -3'"
done
```

## Host-Level Access (session 2026-07-29)

The liam user (uid=1000, gid=1000) asked to give the WebUI container the same permissions as the CLI. The container already had `/home/liam` mounted as `/workspace` with uid=1000 alignment. Two missing pieces were added: Docker socket and SSH agent socket.

### Docker socket

- Socket: `/var/run/docker.sock` (group docker, GID 991)
- Added `group_add: ["991"]` to docker-compose.yml so hermeswebui is in the docker group
- Installed `docker.io` CLI inside the container (slim image doesn't ship it)
- Test: `runuser -u hermeswebui -- docker ps` shows 14 containers

### SSH agent socket

- Socket: `/run/user/1000/openssh_agent` (systemd socket-activated)
- Mounted to `/home/hermeswebui/.ssh/agent.sock` inside the container
- Set `SSH_AUTH_SOCK=/home/hermeswebui/.ssh/agent.sock` env var
- Keys loaded into host agent: github (ED25519), id_ed25519_home, id_rsa_work
- Added `AddKeysToAgent yes` to host `~/.ssh/config` for auto-load on first use
- Test: `ssh -T git@github.com` returns "Hi l0cky12! You've successfully authenticated"

### Full compose addition

```yaml
volumes:
  - /var/run/docker.sock:/var/run/docker.sock
  - /run/user/1000/openssh_agent:/home/hermeswebui/.ssh/agent.sock
environment:
  - SSH_AUTH_SOCK=/home/hermeswebui/.ssh/agent.sock
group_add:
  - "991"
```

### Commands run

```bash
# Check UID/GID on host
id liam                     # uid=1000 gid=1000

# Check container user
docker exec hermes-webui-hermes-webui-1 su -c "id" hermeswebui

# Check existing mounts
docker inspect hermes-webui-hermes-webui-1 --format '{{json .Mounts}}' | python3 -m json.tool

# Test write access
docker exec hermes-webui-hermes-webui-1 sh -c \
  "runuser -u hermeswebui -- sh -c 'touch /workspace/test && rm /workspace/test && echo WRITE_OK'"

# Restart with new mounts
cd /home/liam/hermes-webui && docker compose down && docker compose up -d

# Install docker CLI in container
docker exec hermes-webui-hermes-webui-1 sh -c \
  "apt-get update -qq && apt-get install -y -qq docker.io"

# Verify group membership
docker exec hermes-webui-hermes-webui-1 sh -c \
  "runuser -u hermeswebui -- id"

# Start SSH agent and load keys
systemctl --user start ssh-agent.service
SSH_AUTH_SOCK=/run/user/1000/openssh_agent ssh-add ~/.ssh/github
SSH_AUTH_SOCK=/run/user/1000/openssh_agent ssh-add ~/.ssh/id_ed25519_home
SSH_AUTH_SOCK=/run/user/1000/openssh_agent ssh-add ~/.ssh/id_rsa_work
```
```