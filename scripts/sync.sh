#!/usr/bin/env bash
# Weekly sync: pull fleet, relink its skills, and bring pinned packs and
# Impeccable to whatever INSTALL.md pins. Safe to run any time, any number of
# times. It reads INSTALL.md instead of keeping its own copy of the pins.
set -u
FLEET="${FLEET_DIR:-$HOME/fleet}"
cd "$FLEET" || { echo "sync: $FLEET not found"; exit 1; }
rc=0

echo "== $(date -Is) fleet sync on $(hostname)"

# 1. Fleet itself. A fast-forward pull only, so local edits never get merged over.
git pull --ff-only || { echo "sync: git pull failed, stopping"; exit 1; }
# pstack before the relink, so the relink never removes old skills that
# pstack has not replaced yet.
if bash scripts/install-pstack.sh; then
  python3 scripts/install-skills.py --plugins || rc=1
else
  echo "sync: pstack install failed, skipping the relink"; rc=1
fi

# 2. Packs. Reuse install_pack from INSTALL.md and read the table rows.
eval "$(sed -n '/^install_pack() {/,/^}/p' INSTALL.md)"
if ! declare -F install_pack >/dev/null; then echo "sync: install_pack not found in INSTALL.md"; exit 1; fi
while IFS='|' read -r _ name repo sha glob _; do
  name=$(echo "$name" | xargs); repo=$(echo "$repo" | xargs)
  sha=$(echo "$sha" | xargs); glob=$(echo "$glob" | xargs)
  [[ "$sha" =~ ^[0-9a-f]{40}$ ]] || continue
  install_pack "$name" "$repo" "$sha" "$glob" | grep -v ': unchanged in ' || true
  [ "${PIPESTATUS[0]}" -eq 0 ] || { echo "sync: pack $name failed"; rc=1; }
done < <(grep -E '^\| [a-z0-9-]+ \| https://' INSTALL.md)

# 3. Impeccable. Only where it is already installed: a first install on a new
# machine goes through INSTALL.md, which asks for a settings backup first.
# Without --force, Impeccable says "up to date" and does nothing, so a version
# bump in INSTALL.md needs a manual upgrade (see INSTALL.md).
if [ -e "$HOME/.claude/skills/impeccable" ] || [ -e "$HOME/.agents/skills/impeccable" ]; then
  ver=$(grep -oE 'impeccable@[0-9]+\.[0-9]+\.[0-9]+' INSTALL.md | head -1)
  if [ -n "$ver" ] && command -v npx >/dev/null; then
    ( cd /tmp && npx --yes "$ver" install --providers=claude,codex --scope=global --yes \
        && npx --yes "$ver" telemetry off ) || { echo "sync: impeccable failed"; rc=1; }
  fi
fi

echo "== done, exit $rc"
exit $rc
