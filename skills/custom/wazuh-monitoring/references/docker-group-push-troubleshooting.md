# Docker-listener group-push: "config fixed but still no events" troubleshooting

Scenario: you've correctly configured the `docker-listener` wodle in the manager's agent
group `agent.conf`, restarted the agent, restarted a container — but NO docker alerts
arrive (`grep "docker" /var/ossec/logs/alerts/alerts.json` only returns your own sudo/grep
commands, all pre-change). Worked through 2026-08-14 on NOMMA (manager 10.1.0.124, agent
NOMMA-DOCKER 10.1.0.112, Wazuh 4.14.5).

## Diagnostic ladder (run in this order)

### 1. Is the correct config even in the right file?
- Locate the real group file — never guess the group dir name (case-sensitive, may be
  `Linux-Servers` while the user says "linux server"):
  ```bash
  grep -rl "docker-listener" /var/ossec/etc/shared/ 2>/dev/null
  ```
  Returns the exact `agent.conf` (+ its `merged.mg`) that apply.
- Inspect the wodle block:
  ```bash
  cat /var/ossec/etc/shared/<group>/agent.conf
  ```
  Correct block (only valid v4.14 tags — `docker_url` / `remove_containers` / `pull_on_start`
  are INVALID and crash the wodle):
  ```xml
  <wodle name="docker-listener">
    <disabled>no</disabled>
    <interval>1m</interval>
    <attempts>5</attempts>
    <run_on_start>yes</run_on_start>
  </wodle>
  ```

### 2. Was `merged.mg` regenerated? (the #1 silent killer)
The file shipped to agents is the compiled `merged.mg`, NOT the raw `agent.conf`.
```bash
ls -l /var/ossec/etc/shared/<group>/
```
- If `agent.conf` mtime is NEWER than `merged.mg` → the manager never rebuilt it; the
  agent is still running the OLD config. This is almost always why nothing changed.

### 3. Is the agent inside that group at all?
`agent_control -l | grep <name>` proves connected, not group membership. The group whose
dir `grep -rl` returned is the one that governs the agent.

## Fix (regenerate + push + restart)
```bash
# ON MANAGER (as root)
sudo /var/ossec/bin/agent_groups -s      # regenerate merged for all groups
sudo systemctl restart wazuh-manager

# ON CLIENT 10.1.0.112
sudo systemctl restart wazuh-agent
sleep 5
sudo ls -la /var/ossec/etc/shared/        # confirm group dir landed
```

## Re-test that actually proves flow
- Generate a real Docker event on the client:
  ```bash
  docker restart nomma-it-app-caddy-1
  ```
- Confirm on the MANAGER only (agent has no alerts.json — that file lives on the manager):
  ```bash
  sudo grep "docker" /var/ossec/logs/alerts/alerts.json | tail -3
  ```
  Success = new alerts with `"groups":["docker",...]` and a `data.docker` field, timestamped
  AFTER the container restart. Old sudo/grep commands matching the literal word "docker" are
  a false positive signal that nothing is flowing yet.

## Pitfalls learned
- Searching alerts.json for "docker" matches your own grep/sudo commands; time-filter and
  look for `data.docker` / `groups:[docker]`, not just the substring.
- The root cause here was a stale `merged.mg` (Jul 8) vs. a freshly-edited `agent.conf`
  (Aug 14). Regenerating and restarting is what actually ships the change.
