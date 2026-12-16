#!/usr/bin/env bash
# Install or update the pstack plugin for each agent on this machine, from a
# local checkout pinned to the commit INSTALL.md section 3c names. A second run
# changes nothing. Stops at the first failure.
set -euo pipefail
FLEET="${FLEET_DIR:-$HOME/fleet}"
d="$HOME/.fleet/packs/pstack-claude"
c=$(grep -oE 'pstack commit `[0-9a-f]{40}`' "$FLEET/INSTALL.md" | grep -oE '[0-9a-f]{40}' | head -1)
[ -n "$c" ] || { echo "pstack: no pinned commit in INSTALL.md"; exit 1; }

[ -d "$d/.git" ] || git clone -q https://github.com/michael-denyer/pstack-claude "$d"
git -C "$d" cat-file -e "$c^{commit}" 2>/dev/null || git -C "$d" fetch -q origin
git -C "$d" checkout -q --detach "$c"
[ "$(git -C "$d" rev-parse HEAD)" = "$c" ] || { echo "pstack: checkout is not at $c"; exit 1; }

if command -v claude >/dev/null; then
  # Read each list into a variable first: with pipefail, grep -q closing the
  # pipe early can fail the lister and look like a miss.
  list=$(claude plugin marketplace list)
  grep -qxF "    Source: Folder ($d)" <<<"$list" || claude plugin marketplace add "$d"
  claude plugin install pstack@pstack-claude
fi
if command -v codex >/dev/null; then
  list=$(codex plugin marketplace list)
  awk -v d="$d" '$1 == "pstack-claude" && $2 == d { f = 1 } END { exit !f }' <<<"$list" \
    || codex plugin marketplace add "$d"
  codex plugin add pstack@pstack-claude
fi
if command -v grok >/dev/null; then
  list=$(grok plugin list)
  grep -qF "[local: $d/plugins/pstack]" <<<"$list" || grok plugin install "$d/plugins/pstack" --trust
  grok plugin enable pstack
fi
echo "pstack: at $c"
