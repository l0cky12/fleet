#!/usr/bin/env bash
# Hermes WebUI watchdog — checks port 8787, restarts the container if down.
# Non-agent mode: emits STDOUT only when it had to act (or on repeated failure),
# so a cron job stays silent when everything is healthy.
#
# Designed to run as a no_agent cron job (cronjob tool, no_agent=true, script=<this>).
# Also safe to run manually: it exits 0 and prints nothing when healthy.
set -u

CONTAINER="hermes-webui-hermes-webui-1"
COMPOSE_DIR="/home/liam/hermes-webui"
URL="http://127.0.0.1:8787/"
HEALTH_TIMEOUT=10

# 1) Version-mismatch check: host hermes-agent updated while container ran.
#    Host source is bind-mounted; container stages a copy at /app/hermes-agent-src
#    only when .deps_installed is absent. If versions differ, the container's
#    agent is stale -> clear the cache and restart so init reinstalls.
HOST_SRC="/home/liam/.hermes/hermes-agent"
HOST_VER=$(grep -m1 '^version' "$HOST_SRC/pyproject.toml" 2>/dev/null | cut -d'"' -f2)
CONT_VER=$(docker exec "$CONTAINER" grep -m1 '^version' /app/hermes-agent-src/pyproject.toml 2>/dev/null | cut -d'"' -f2)
if [ -n "$HOST_VER" ] && [ -n "$CONT_VER" ] && [ "$HOST_VER" != "$CONT_VER" ]; then
  docker exec "$CONTAINER" rm -f /app/venv/.deps_installed >/dev/null 2>&1
  docker restart "$CONTAINER" >/dev/null 2>&1
  echo "WATCHDOG: hermes-agent version mismatch (host $HOST_VER vs container $CONT_VER) — cleared dep cache and restarted."
  JUST_RESTARTED=1
elif docker exec "$CONTAINER" test -f /app/venv/.deps_installed >/dev/null 2>&1; then
  exit 0   # versions match and cache intact — healthy
fi

# 2) Port not answering. Check container state.
STATE="$(docker inspect -f '{{.State.Status}}' "$CONTAINER" 2>/dev/null || echo 'missing')"
if [ "$STATE" = "running" ] && [ -z "${JUST_RESTARTED:-}" ]; then
  # Container up but not serving — restart it (re-runs init, clears stale gateway).
  docker restart "$CONTAINER" >/dev/null 2>&1 || true
  echo "WATCHDOG: $CONTAINER was running but not serving on 8787 — restarted it."
else
  # Container stopped/missing — recreate via compose. Force base home to avoid
  # the HERMES_HOME profile-leak mount bug (see SKILL.md "Multi-Profile Discovery").
  (
    cd "$COMPOSE_DIR" || exit 1
    HERMES_HOME=/home/liam/.hermes docker compose up --detach --force-recreate hermes-webui >/dev/null 2>&1
  ) || { echo "WATCHDOG: failed to start $CONTAINER via compose — needs manual attention."; exit 1; }
  echo "WATCHDOG: $CONTAINER was $STATE — recreated it via docker compose."
fi

# 3) Give it time to boot, then confirm recovery.
for _ in $(seq 1 "$HEALTH_TIMEOUT"); do
  if curl -s -o /dev/null --max-time 5 "$URL"; then
    echo "WATCHDOG: recovery confirmed — $CONTAINER is serving on 8787 again."
    exit 0
  fi
  sleep 5
done

echo "WATCHDOG: $CONTAINER still not serving after recovery attempt — NEEDS MANUAL ATTENTION."
exit 1
