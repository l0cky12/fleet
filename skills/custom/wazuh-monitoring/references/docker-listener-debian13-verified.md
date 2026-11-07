# Docker-listener on Debian 13 (trixie) — Verified (2026-08-17)

Verified facts for setting up a Wazuh agent with the `docker-listener` wodle on a
Debian 13 ("trixie") host reporting to an existing manager at 10.1.0.124 via
manager-push group config. Every claim cross-checked against ≥3 independent sources
(official [Wazuh docs](https://documentation.wazuh.com), the upstream
[`wmodules-docker.c`](https://github.com/wazuh/wazuh/blob/master/src/config/wmodules-docker.c)
parser + its unit test, distro/package repos, and reputable third-party guides).
Current-stable line: **4.14.x** (latest 4.14.7). Subtle version cells called out.

## Verdict summary

| Claim | Verdict | Version |
|---|---|---|
| Debian 13 (trixie) is an officially supported agent OS | CONFIRMED (tier-1 "Major", no central components) | 4.14.0+ |
| Same Wazuh apt repo line works on trixie | CONFIRMED — repo suite is `stable`, not a Debian codename | all 4.x |
| docker-listener accepts ONLY `disabled`/`run_on_start`/`attempts`/sched tags | CONFIRMED (from parser source) | 4.14.x |
| Interval default = 1m (not 10m) for this wodle | CONFIRMED | 4.14.x |
| run_on_start NOT defaulted in source (docs say it is — conflict) | CONFIRMED-with-doc-conflict, set it explicitly | 4.14.x |
| Default socket `unix:///var/run/docker.sock` via DOCKER_HOST; all events forwarded | CONFIRMED | 4.14.x |
| Requires the `docker` Python SDK on the agent | CONFIRMED (often missed) | 4.14.x |
| Manager must be ≥ 4.14.4 for built-in docker rules to fire | CONFIRMED (a016ef4c) | ≥ 4.14.4 |

## Debian 13 apt repo + install (official path — trixie IS supported)

```bash
# 1. deps — lsb-release is a REQUIRED hard dep and is often missing on trixie
apt-get update && apt-get install -y gnupg apt-transport-https lsb-release

# 2. GPG key
curl -s https://packages.wazuh.com/key/GPG-KEY-WAZUH \
  | gpg --no-default-keyring --keyring gnupg-ring:/usr/share/keyrings/wazuh.gpg --import \
  && chmod 644 /usr/share/keyrings/wazuh.gpg

# 3. repo — suite "stable" (NOT a Debian codename) covers all Debian/Ubuntu incl. trixie
echo "deb [signed-by=/usr/share/keyrings/wazuh.gpg] https://packages.wazuh.com/4.x/apt/ stable main" \
  | tee -a /etc/apt/sources.list.d/wazuh.list
apt-get update

# 4. install + enroll (deployment-variable path; agent-auth runs automatically)
WAZUH_MANAGER="10.1.0.124" \
WAZUH_REGISTRATION_SERVER="10.1.0.124" \
WAZUH_AGENT_NAME="<hostname>" \
WAZUH_AGENT_GROUP="Linux-Servers" \
apt-get install -y wazuh-agent

systemctl daemon-reload
systemctl enable wazuh-agent
systemctl start wazuh-agent
```

### trixie gotchas
- **`lsb-release` hard dep missing on trixie.** Prefer `apt-get install -y wazuh-agent`
  (resolves deps) over `dpkg -i` a manually-downloaded `.deb`. If it lands half-installed,
  `ossec.conf` keeps `MANAGER_IP`; recover with `WAZUH_MANAGER="10.1.0.124" apt-get --fix-broken install`
  (re-export the var).
- **trixie removed `software-properties-common`** — breaks only the *server*
  `wazuh-install.sh`, irrelevant to the agent (and the manager already exists here).
- Python 3.13 (trixie default) is within the docker-SDK-supported 3.8–3.13 range.
- Version pin recommended: `echo "wazuh-agent hold" | dpkg --set-selections` to prevent
  upgrades past the manager's version. Compatibility guaranteed when manager ≥ agent.

## Exact valid docker-listener wodle block

```xml
<wodle name="docker-listener">
  <disabled>no</disabled>
  <interval>1m</interval>
  <attempts>5</attempts>
  <run_on_start>yes</run_on_start>
</wodle>
```
Manager-push (group policy): wrap the same block in
`<agent_config os="Linux"> ... </agent_config>` inside
`/var/ossec/etc/shared/<group>/agent.conf`.

**Invalid tags — do NOT add:** `<docker_url>`, `<remove_containers>`, `<pull_on_start>`.
The `wmodules-docker.c` parser only accepts `disabled`, `run_on_start`, `attempts`,
`interval`, `day`, `wday`, `time`; anything else causes
`"No such tag '<X>' at module 'docker-listener'."` and the wodle FAILS to load entirely.
The socket path is read from `DOCKER_HOST` (default `unix:///var/run/docker.sock`). The
wodle forwards ALL events — no event-type filter.

## Version traps (highest-value gotchas)

1. **`run_on_start` doc conflict.** Official docs state the listener "runs on start by
   default," but the 4.14.x `wm_docker.h` source zeroes the flags struct and only sets
   `enabled=1` — `run_on_start` is never defaulted to 1. **Always set `run_on_start=yes`**
   or the first events are delayed until the next interval tick.
2. **Manager ≥ 4.14.4 for docker lifecycle alerts.** Pre-4.14.4 built-in rules matched the
   deprecated `docker.status` field, but the listener emits `docker.Action`. On Docker
   Engine API v1.52+ no `status` field exists, so create/start/stop alerts SILENTLY never
   fire. Fixed in 4.14.4 (commit a016ef4c, PR #34376). **If "no docker alerts" and the
   listener is clearly running, check the MANAGER version first** — 4.14.0–4.14.3 needs a
   manager upgrade, not config changes.

## Agent host prerequisites (often missed)

```bash
# docker-listener runs as the 'wazuh' user and needs the Docker Python SDK
python3 -c "import docker" || pip3 install docker==7.1.0 urllib3==1.26.20 requests==2.32.2

# socket access — root-EQUIVALENT on host (owner sign-off REQUIRED on a work host)
usermod -aG docker wazuh
systemctl restart wazuh-agent
sudo -u wazuh docker ps        # must return running containers = proof
ls -l /var/run/docker.sock     # expected root:docker 660
echo $DOCKER_HOST              # unset -> default unix:///var/run/docker.sock
```

## Manager-push workflow (force merged.mg regen)

```bash
# ON MANAGER (root)
grep -rl "docker-listener" /var/ossec/etc/shared/ 2>/dev/null   # find real group dir (case-sensitive)
# edit /var/ossec/etc/shared/<group>/agent.conf -> add the <agent_config os="Linux"> block
ls -l /var/ossec/etc/shared/<group>/                          # merged.mg must be newer than agent.conf
sudo /var/ossec/bin/agent_groups -s && sudo systemctl restart wazuh-manager   # force regen if stale
# ON CLIENT
sudo systemctl restart wazuh-agent                            # required to START the wodle
sleep 5
sudo ls -la /var/ossec/etc/shared/
grep -i "docker-listener" /var/ossec/logs/ossec.log | tail    # expect "starting to listen"
```

## Where alerts surface
- **Manager only** (`/var/ossec/logs/alerts/alerts.json`, `rule.groups: docker` or
  `data.docker: *`) — agents have no alerts.json.
- Dashboard: Discover → `rule.groups: docker`.
- Built-in JSON decoder + rules `87900–87999` (e.g. 87903 "Docker: Container ... started").
  No custom decoder needed for basic container events.

## Sources
- https://documentation.wazuh.com/current/user-manual/capabilities/container-security/monitoring-docker.html
- https://documentation.wazuh.com/current/user-manual/reference/ossec-conf/wodle-docker.html
- https://github.com/wazuh/wazuh/blob/master/src/config/wmodules-docker.c
- https://github.com/wazuh/wazuh/blob/master/src/wazuh_modules/wm_docker.h
- https://github.com/wazuh/wazuh/issues/31357, /31358, /31360 (Debian 13 agent support)
- https://github.com/wazuh/wazuh/issues/35581 (trixie lsb-release half-install trap)
- https://github.com/wazuh/wazuh/issues/33635 + PR #34376 (docker.status -> docker.Action, 4.14.4)
- https://github.com/wazuh/wazuh/discussions/36195 (pip docker SDK requirement)