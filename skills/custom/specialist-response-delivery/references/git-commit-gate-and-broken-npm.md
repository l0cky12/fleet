# Git commit gate + broken-npm invocation recipe

Session detail for the "commit-and-push WIP under a build/test gate" section.
Captures the concrete tooling steps that worked in a TypeScript/Node repo
(React + Vite + vitest + Express) on this box.

## Running build + tests when the PATH `npm` wrapper is broken

The `npm` on PATH can be a profile-pinned wrapper whose shebang points at a
missing `npm-cli.js` (error: `Cannot find module '.../bin/npm-cli.js'`). The
`node` binary itself still works. Don't install anything — locate the real
`npm-cli.js` under the node install and invoke it with node:

```bash
# node resolves correctly
which node                      # e.g. /home/liam/.local/bin/node -> <hermes node>

# find the real npm-cli.js anywhere under the node install / local opt
find "$(dirname "$(dirname "$(readlink -f "$(which node)")")")" -name npm-cli.js 2>/dev/null
# e.g. /home/liam/.hermes/node/lib/node_modules/npm/bin/npm-cli.js

NPMCLI=/home/liam/.hermes/node/lib/node_modules/npm/bin/npm-cli.js
node "$NPMCLI" run build 2>&1 | tail -40; echo "BUILD_EXIT=${PIPESTATUS[0]}"
node "$NPMCLI" run test  2>&1 | tail -40; echo "TEST_EXIT=${PIPESTATUS[0]}"
```

Key points:
- `node_modules` already exists in the repo; the build/test scripts resolve deps
  from it, so only the `npm` launcher itself is broken — `node <npm-cli.js>` fixes
  it without any install.
- Capture `EXIT=` codes (`${PIPESTATUS[0]}` right after the pipe) — the exit code,
  not just the printed summary, is the gate evidence.
- `node -v` works even when `npm -v` throws, so verify each separately.

## Enumerating failures fast

For a vitest suite, filter the full run to the FAIL lines to get the failing
files + test names + counts:

```bash
node "$NPMCLI" run test 2>&1 | grep -E "^( FAIL | ✓|✗| ×)"
# summary line: "Test Files 5 failed | 16 passed (21)" / "Tests 23 failed | 153 passed (176)"
```

Group failures into **code-completeness** (a test imports/asserts an export that
does not exist in the current source — e.g. `TypeError: X is not a function`,
`Module '...' has no exported member 'Y'`) vs **environment** (missing `.env`,
DB reachability, local tooling). Distinguishing these is what lets you report
"the WIP is genuinely incomplete" rather than "my box is misconfigured".

## Verifying the remote is reachable before promising a push

```bash
git ls-remote origin master
# FAILS with: ssh: Could not resolve hostname <alias>: Name or service not known
grep -n "Host \|HostName" ~/.ssh/config   # confirm whether the host alias exists
```

If the alias is missing, that is a second, independent blocker — report it
separately, but it does not replace the build/test gate.

## Non-app files to exclude from any commit

- `.claude/` (settings), generated review reports (e.g. `docs/security-audit-report.md`),
  and any `.env*` (gitignored anyway). Only commit code the deployed app needs.
