---
name: container-security-audit
description: Security audit of Docker Compose stacks in LXC containers.
---

# Read-only container security audit

Use when the user asks you to security-audit a containerized service (Docker Compose app inside an LXC, VM, or bare-metal server). The deliverable is a severity-ranked findings report — no changes, no installs, no restarts.

## Prerequisites

- Root or escalation-free SSH to the host (PVE: use `pct exec <vmid> -- <cmd>` via host SSH).
- The audit profile (cerberus) is strictly read-only — dispatch there with read-only instructions.
- If the user needs to grant access first (add SSH key, share UFW control), handle that as a separate orchestration step before dispatching the audit.

## Procedure — ordered checklist

### 1. Gather the compose stack definition

```
sudo cat /path/to/docker-compose.yml
```

Check:
- **Secrets in plaintext** (EMAIL_SERVER smtp://user:pass@... — the most common high severity). Any plaintext password, token, or API key directly in the compose file → flag as Critical/High. Recommend move to `.env` + `chmod 600`.
- **Exposed ports** — any service publishing `0.0.0.0:P->P` vs `127.0.0.1:P->P`. Services that should be internal only (DB, search, monitoring) must not publish to `0.0.0.0`.
- **Docker socket mounts** — any `docker.sock` mount without `:ro` suffix → container escape risk. Flag and add `:ro` unless the container legitimately needs rw (e.g. Portainer).
- **Unpinned image tags** (`:latest`, `:alpine` with no version) → supply-chain drift risk. Note the current image digest.
- **Container runtime hardening** — `cap_drop: ALL`, `no-new-privileges: true`, `user: <non-root-uid>` on each service. Missing these on any production-exposed service is a finding.
- **Unnecessary services** sharing the same compose file (cAdvisor, Promtail, Beszel, monitoring agents). Flag if they expose ports/volumes that widen the blast radius vs the main app.

### 2. Inspect .env file and surrounding scripts

```
ls -la /path/to/app-dir/.env
ls -la /path/to/app-dir/*.sh
cat /path/to/app-dir/.env | grep -E '(PASSWORD|SECRET|KEY|TOKEN|PASS)' -i
```

Check:
- **File permissions** — `.env` must be `600` or `640`, not `644` or above. Scripts containing secrets must not be world-readable.
- **Credential scripts** — any `file.sh`, `reset-pass.sh`, or similar containing plaintext credentials from past password resets. Flag for deletion.
- **Registration / demo flags** — `NEXT_PUBLIC_DISABLE_REGISTRATION` empty → open registration, especially if `BASE_URL` points at a public domain. Critical if reachable from internet.
- **Unset but security-relevant keys** — `MEILI_MASTER_KEY`, `SPACES_SECRET`, etc. Flag with context (docker-internal vs external exposure).

### 3. Inspect running container configuration

```
docker ps --format "table {{.Names}}\t{{.Image}}\t{{.Ports}}\t{{.Status}}" --no-trunc
docker inspect <container> --format '{{range .Mounts}}{{.Source}} -> {{.Destination}} ({{.Mode}}){{println}}{{end}}'
docker inspect <container> --format 'Privileged: {{.HostConfig.Privileged}}, User: {{.Config.User}}'
```

Cross-check against the compose file — runtime config sometimes differs (AFTER deploy overrides).

### 4. Port exposure scan

```
ss -tlnp
```

Check every listening address:
- `0.0.0.0:N` = accessible from every interface on the host (all LAN, potentially WAN if forwarded).
- `127.0.0.1:N` = localhost-only.
- Ports bound to docker-proxy (the Docker bridge) that don't match compose's `ports:` — possible abandoned containers or manual runs.
- `rsyslogd`, `node_exporter`, etc. listening on `0.0.0.0` — known exposure if they shouldn't be LAN-accessible.

### 5. Firewall review

```
sudo ufw status verbose
```

Check:
- **Default policy** — must be `deny (incoming)`.
- **Every ALLOW rule** — does a service actually listen on that port? Stale rules (no listener) widen the white-noise surface.
- **Admin access rules** — SSH rule must exist on the right port, ideally restricted by source IP if the user's network allows it.
- **SSH hardening** — verify via `sshd -T` or `sudo grep` in sshd_config: `Port`, `PermitRootLogin`, `PasswordAuthentication`, `PubkeyAuthentication`. Expected: non-default port, `without-password` or `no`, `no`, `yes`.

### 6. Auth endpoint test

```
curl -s -o /dev/null -w "%{http_code}" http://localhost:<port>/
curl -s -o /dev/null -w "%{http_code}" http://localhost:<port>/register
curl -s -o /dev/null -w "%{http_code}" http://localhost:<port>/api/__healthcheck
```

- `/register` returning 200 on a registration-disabled app → the flag isn't wired.
- Healthcheck endpoints with no auth → information disclosure.
- `/api`, `/admin`, `/graphql` with no auth — flag as info/low depending on exposure.

### 7. CT/LXC config review (only for LXC hosts like Proxmox)

```
pct config <vmid>
```

Check:
- **Unprivileged: 1** — privileged containers have higher blast radius. Flag if privileged with no legitimate need (tun devices, fuse for Kasm may require it — note the tradeoff).
- **Features** — only the minimum set (`nesting=1`, `keyctl=1`, `fuse=1`). Remove unused.
- **Mount points** — no host-bind mounts that cross CT boundaries (`/var/run/docker.sock` mount inside the CT? That gives this CT Docker control on the host).
- **Storage** — which storage pool the CT rootfs lives on; if it's on a shared thin pool nearing capacity, flag as risk.

### 8. System hardening

```
fail2ban-client status
sudo cat /etc/fail2ban/jail.local 2>/dev/null | grep -E '\[.*\]|enabled|port|maxretry|bantime'
```

- Bare minimum: fail2ban should be installed with an sshd jail on the correct port. More than one jail on different services is a positive sign.
- Check uptime via `uptime` — freshly rebooted systems may not have running fail2ban even if configured.

## Acceptance criteria for accepting a cerberus return

- Every checked item above is covered — no skipped checks without a stated reason.
- Findings are severity-ranked and each has concrete evidence (the command + truncated output) and a specific remediation instruction.
- Credential findings at Critical/High note that the credential is now visible in the transcript and must be rotated.
- No false claims about exposure — a port bind is verified by `ss -tlnp`, not by guessing.
- The distinction between docker-internal exposure and LAN/public exposure is clean.
- Positive findings (well-configured items) are included so the user knows what's good.

## Pitfalls

- **Placing EMAIL_SERVER in .env** when the compose file sets it directly loses the reference if the user doesn't rebuild. Document that compose needs `EMAIL_SERVER=${EMAIL_SERVER}` and .env gets the actual value.
- **MEILI_MASTER_KEY is a low-risk finding** — enabling it on an existing meilisearch may break search in the app. Skip unless the user explicitly asks; document the gap.
- **Postgres cap_drop ALL often breaks replication/backup.** Don't propose it for postgres containers.
- **`pct config` only shows CT-level settings** — does NOT show container-level Docker config. Use `docker inspect` for that.
- **bind 8089 to localhost** for cAdvisor recommendation — but that requires changing the compose `ports:` line, which restarts the container. Flag the change+restart cost alongside the finding.
- **Fail2ban maxretry 5 for web apps is permissive** — login brute-force may need 3 with a longer ban. Suggest the right threshold for an internet-facing service vs homelab.
- **Stale UFW rules** (no listener) are medium-low — removing them is safe closing time but not the highest priority.
- **Do NOT run nmap, nikto, or live network scan tools** — this is a config audit, not a penetration test. Use only `ss`, `curl`, `docker inspect`, file reads.
- **The successor fix agent needs the same SSH access pattern** — `-i "$HOME/.ssh/id_ed25519" -o IdentitiesOnly=yes` is required on this host. Include it in any delegation contract for SSH-based work.

## Related

See `references/php-cve-assessment.md` for auditing a PHP web app's exposure to a reported CVE — handler check, OS, version vs patched release, Docker vs bare-metal update paths.

See `references/docker-fail2ban-setup.md` for implementing fail2ban monitoring on a container that the audit flagged.