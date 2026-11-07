# Deploying self-built Docker apps to a hardened homelab host

Full working pattern from a real session (2026-08): secure a fresh homelab LXC
host with CIS first, then ship two `build: .` Docker Compose apps whose secrets
are gitignored and exist only on the origin machine. Generalize to any homelab.

## The SSH key-discovery gotcha (Hernes container)

When running SSH/rsync from inside the Hermes container, `$HOME` is REMAPPED, so
`ssh` does NOT auto-discover keys that live under the real user home
(`/home/liam/.ssh/`). Symptoms: `BatchMode` ssh says
`Permission denied (publickey,password)` even though the key is present, and
`cat ~/.ssh/config` fails because `~` points at the profile's remapped home.

Fix — always pass the key explicitly and use the `root` user:
```bash
ssh  -i /home/liam/.ssh/id_ed25519_home \
     -o StrictHostKeyChecking=accept-new -o BatchMode=yes \
     root@10.2.1.138 '<cmd>'
```
Do NOT try `ssh liam@<host>` — for these hardened/lab hosts only `root` is
authorized via the homelab key. `ping` is also blocked inside the container
(no raw socket); probe liveness with a TCP/SSH connect instead.

## Working homelab TARGET org

```
/srv/apps/<app>/          # full project copy (source + .env + .dockerignore)
/srv/apps/<app>/docker-compose.yml
```

## Secure-then-deploy order (locked)

1. CIS-harden the host FIRST (see `cis-benchmark-adaptation`). Then the UFW
   default already denies incoming; you only add the app ports.
2. Install Docker on Debian 13 Trixie: `apt install docker.io docker-compose`
   — there is NO `docker-compose-v2` package in Trixie; compose v2.26+ ships
   bundled in `docker.io`. Verify with `docker compose version`, NOT the v1
   `docker-compose --version`.
3. Open the app ports in UFW: `ufw allow <port>/tcp` (SSH 22/tcp already allowed).
   Re-verify `ufw status` lists 22 + the app ports.

## Shipping a `build: .` app WITH its gitignored secrets

These apps build from local source (`build: .`, not prebuilt images), so the
FULL project dir must land on the host. Their `.env` is gitignored and lives in
NO git repo (repo may not even exist for the app). Copy the whole thing with a
one-shot rsync over the ssh key, INCLUDING hidden files:

```bash
mkdir -p /srv/apps   # on target
rsync -az -e "ssh -i /home/liam/.ssh/id_ed25519_home -o StrictHostKeyChecking=accept-new -o BatchMode=yes" \
  /home/liam/Projects/<app>/ root@10.2.1.138:/srv/apps/<app>/
```
`rsync -a` copies hidden files by default — do NOT exclude `.env` or
`.dockerignore`.

**If `rsync` is NOT installed on the ORIGIN container** (often the case on
Hermes/dev containers, and you usually can't `apt install` it there — no root /
no dpkg lock), fall back to `tar`-over-SSH. `tar -czf - .` over `.` is
equivalent to `rsync -a` for hidden-file preservation (`.` includes dotfiles),
and needs no extra binary. Proven on the 2026-08 homelab deploy:

```bash
cd /home/liam/Projects
tar -C <app> -czf - . | \
  ssh -i /home/liam/.ssh/id_ed25519_home -o BatchMode=yes \
    root@10.2.1.138 'mkdir -p /srv/apps/<app> && tar -C /srv/apps/<app> -xzf -'
```

Unlike rsync, `tar` gives NO diff / itemize / checksum feedback — so in this
path the `md5sum` both-sides verification below is MANDATORY, not optional, to
prove `.env` and source landed intact.

## Secrets handling rules

- Transport each `.env` once; verify it landed intact by checksum, e.g.
  `md5sum` of the `.env` + `docker-compose.yml` on both sides, or
  `rsync -n -az --itemize-changes` to prove no diffs.
- NEVER print `.env` values (POSTGRES_PASSWORD, OPENROUTER_API_KEY,
  ADMIN_PASSWORD_HASH, SECRET_KEY, API_TOKEN, ...) in reports, logs, or the
  final answer. Report only the path + that the transfer verification passed.

## Bring-up + verify

```bash
cd /srv/apps/<app> && docker compose up -d --build
# wait for the compose healthcheck (db first via depends_on: condition: service_healthy)
docker compose ps
docker ps                      # health states
# from ORIGIN container, not host:
curl -sS -o /dev/null -w '%{http_code}\n' http://10.2.1.138:<port>/
```
Acceptance: compose healthy, port reachable (2xx/3xx, not connection refused),
`:22` + app ports all in `ufw status`, containers `restart: unless-stopped`.
Do not let the container runtime go down (some homelab webtops are always-on —
do not stop unrelated workloads).

## Port-numbering convention (this user)

Homelab apps run numbered consistently across hosts (e.g. finance-dashboard
hard-coded to `8081:8080` because 8080 was claimed by another app on one host —
and the compose file itself notes to set it back to 8080 where free). Liam chose
to MATCH the existing host's numbering (keep 8081) rather than switch to free
8080. When an app's host-side port is ambiguous, ask which convention to use
instead of guessing.
