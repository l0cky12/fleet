# Docker Container Monitoring via docker-listener (NOMMA)

Enable Wazuh to monitor running Docker containers on a Linux Docker host by
configuring the agent-side `docker-listener` wodle and reporting to the NOMMA
single Wazuh manager. Worked from a real NOMMA discovery scoping session
(Aug 2026).

## The accurate mental model

- The `docker-listener` **wodle runs on the agent** (each Docker host), not the
  manager. It polls the Docker Engine API socket and forwards events.
- The manager is a **single host at `10.1.0.124`** in the NOMMA deployment.
  Control plane TCP **1514** (secure connection), agent enrollment TCP **1515**.
- Docker events are captured **forward-only** from wodle start — there is no
  historical backfill.
- **Alerts live on the manager.** Docker events arrive at the manager as alerts
  in `/var/ossec/logs/alerts/alerts.json`. The agent does NOT have this file —
  checking `alerts.json` on the agent returns "No such file" and that is normal.
  Always verify from the manager or Wazuh dashboard (Discover → `rule.groups: docker`).

## Two deployment paths

| Path | Where config lives | When to use |
|------|-------------------|-------------|
| **Agent-side** (direct) | Agent's `/var/ossec/etc/ossec.conf` | Standalone hosts, or per-host independent config |
| **Manager push** (group policy) | Manager: `/var/ossec/etc/shared/<group>/agent.conf` | Fleet management — push wodle to all agents in a group. **No agent-side ossec.conf edits needed.** |

## Manager push (group policy) — exact format

The group config file at `/var/ossec/etc/shared/<group-name>/agent.conf` must
wrap wodle blocks inside `<agent_config os="Linux">`:

```xml
<agent_config os="Linux">
    <wodle name="docker-listener">
      <disabled>no</disabled>
      <interval>1m</interval>
      <attempts>5</attempts>
      <run_on_start>yes</run_on_start>
   </wodle>
</agent_config>
```

### ⚠️ CRITICAL: No such tag errors

The Wazuh 4.14 docker-listener C config parser (`wmodules-docker.c`) ONLY accepts these child elements: `disabled`, `run_on_start`, `attempts`, and scheduling tags (`interval`, `day`, `wday`, `time`). Tags like `<docker_url>`, `<remove_containers>`, and `<pull_on_start>` produce `"No such tag"` errors and the wodle fails to load. The Docker socket path is configured via the `DOCKER_HOST` environment variable (defaults to `unix:///var/run/docker.sock`). The wodle forwards ALL Docker events it receives — there is no event-type filter.

### ⚠️ Critical: defaults trap

A bare block with just `<disabled>no</disabled>` uses defaults:
- `run_on_start` → **not set** (in v4.14.5 `wm_docker_read` callocs the flags
  struct and only sets `enabled`, never defaulting `run_on_start` to 1) — so the
  wodle won't activate until the next interval tick.
- `interval` → **1m** (`WM_DOCKER_DEF_INTERVAL = 60`; docs default `1m`). It is
  NOT 10m for this wodle (10m is the default for `command`/`azure-logs`).
- Docker socket path is NOT configurable via XML — it uses the `DOCKER_HOST`
  environment variable (defaults to `unix:///var/run/docker.sock`)

**Consequence:** If the group config is bare, restarting the agent does NOT
start the docker-listener immediately (first events wait for the next interval
tick). Always add `run_on_start=yes` and `interval=1m`.

### Agent-side verification (after restart)

```bash
# Did the agent pull the group config?
grep -i "group\|agent.conf" /var/ossec/logs/ossec.log | tail -5

# Is the docker-listener wodle running?
grep -i "docker-listener" /var/ossec/logs/ossec.log | tail -5

# Is the agent connected to the manager?
grep "Connected to the server" /var/ossec/logs/ossec.log | tail -2
```

## Discovery-scoping checklist (READ-ONLY Phase 1)

Run these *before* any change, and present them for approval:

1. **Remote reachability first** — do not assume SSH works. From a management
   box on a different subnet, `nc -zv <host> 22` / `ssh` timeout may be a
   routing/network block (no route to that VLAN), not a credential failure.
   Check `ip route get <host>` and whether a route to the target network exists
   before blaming the key. If the fleet is on a separate management VLAN from
   the Docker hosts, plan a jump host / on-host session, and say so honestly
   rather than fabricating access.
2. **Agent presence:** `dpkg -l | grep wazuh` / `rpm -qa | grep wazuh`;
   check `/var/ossec` and `/var/lib/wazuh-agent`; `systemctl status wazuh-agent`;
   and the manager target in `ossec.conf` `<server><address>`.
   Present + connected → config-only. Absent → install the Wazuh 4.x agent and
   enroll (agent-auth; manager 10.1.0.124, 1514/1515).
3. **Docker availability:** `docker version`; `docker ps` for running
   containers; `echo $DOCKER_HOST` (unset → defaults to `/var/run/docker.sock`).
4. **Socket access (the classic failure):** `ls -l /var/run/docker.sock`.
   The wodle runs as `wazuh`. `root:docker 660` → add `wazuh` to group `docker`;
   `root:root 660` → group membership or socket perms. **Root-equivalent —
   owner sign-off required** on a production/work host.
5. **Manager reachability from the host:** `nc -zv 10.1.0.124 1514` (must be
   tested *from the target host*, not a management box). If `nc` is not
   available, use the bash `/dev/tcp` fallback:
   `timeout 5 bash -c 'echo > /dev/tcp/10.1.0.124/1514' && echo OK || echo FAIL`.
   Also test port 1515 for enrollment/config pull.
6. **Existing config:** grep `docker-listener` in the agent `ossec.conf`; note
   whether any docker group exists in decoders/rules. The NOMMA centralized
   ruleset is 0900-0913 (no docker group by default — add one).

## Exact wodle block (Phase 2, after approval)

Merge into agent `/var/ossec/etc/ossec.conf` under `<ossec_config>`:

```xml
<wodle name="docker-listener">
  <disabled>no</disabled>
  <interval>1m</interval>
  <attempts>5</attempts>
  <run_on_start>yes</run_on_start>
</wodle>
```

Validate with `xmllint --noout /var/ossec/etc/ossec.conf`, then
`systemctl restart wazuh-agent`.

## Decoders and rules

Wazuh ships a **built-in** Docker integration — the bundled decoder already
parses docker-listener JSON into the `docker` group. No custom decoder needed
for basic container events.

For useful alerting, add local rules to `/var/ossec/etc/rules/local_rules.xml`
in **103000-103099**:
- Base classifier level 3, group `docker,`, matching `decoded.as: docker`
- New container created/started level 5-7; paused/stopped/removed level 5
- Privileged/root-action container level 10+ (MITRE T1610, T1078)
- Suspicious image pull level 7+; optional frequency rule for churn detection.

## Verification (manager side)

```sh
/var/ossec/bin/agent_control -l | grep <agent-name>
grep "docker" /var/ossec/logs/alerts/alerts.json | tail -20
grep -i "docker-listener" /var/ossec/logs/ossec.log | tail
# dashboard Discover: rule.groups: docker   (or data.docker: *)
```

Confirm container names / actions / `data.docker.*` fields render before tuning
rule levels up (start low; an active app host generates noise).

## Key environment facts (NOMMA)

- Manager: single host `10.1.0.124` (ports 1514/1515).
- The `nomma-it-app` on `10.1.0.112` runs Docker Compose (nomma-it-app +
  postgres + caddy services) as `docker:docker` under `/home/docker/nomma-it-app/`.
- Also running: `jc21/nginx-proxy-manager`, `ghcr.io/gethomepage/homepage:latest`.
- Management/orchestrator box was on `10.2.1.0/24` with **no route to the
  10.1.x.x work network** — SSH to `10.1.0.112` timed out at the network layer.
  Access to on-VLAN hosts required a routable path / jump host / on-host session.