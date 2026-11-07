# Debian Tool Installation Workarounds (PEP 668 + npm)

This system (Debian/PVE) ships with a PEP 668-locked system Python and a Node.js without npm in PATH. These are not bugs — they're Debian packaging conventions. This file documents the durable workarounds.

## PEP 668: pip on a locked system Python

The system Python at `/usr/bin/python3` has `pip` absent and `python3 -m ensurepip` disabled. Installing via `pip3` or `pip` fails with `externally-managed-environment`.

**Fix — always use a venv:**

```bash
python3 -m venv ~/.my-tool-venv
source ~/.my-tool-venv/bin/activate
pip install <package>
```

The venv provides its own pip. No sudo needed, no system Python conflict.

### When you need a CLI on PATH persistently

After creating the venv and installing the tool, use a wrapper or alias:

```bash
# Option A: Add to PATH in ~/.bashrc / ~/.profile
export PATH="$HOME/.my-tool-venv/bin:$PATH"

# Option B: Symlink to ~/.local/bin
ln -s ~/.my-tool-venv/bin/<tool> ~/.local/bin/
```

### Reference: pipx alternative

If pipx is available (`apt install pipx` when sudo is available), prefer it — it handles venv management automatically. Otherwise, manual venv is the pattern.

## npm: installed but not on PATH

Node.js is installed at `/usr/bin/node` (package `nodejs`), but npm is a corepack shim at `/usr/share/nodejs/corepack/shims/npm`. The global npm directory is owned by root, so `npm install -g` fails without sudo.

**Fix — use corepack shims + local prefix:**

```bash
# 1. Add corepack shims to PATH
export PATH="/usr/share/nodejs/corepack/shims:$PATH"

# 2. Set local prefix (writable by user)
npm config set prefix ~/.npm-global

# 3. Now npm install -g works
npm install -g <package>

# 4. Add the local bin to PATH
export PATH="$HOME/.npm-global/bin:$PATH"
```

### One-liner for the session

```bash
export PATH="/usr/share/nodejs/corepack/shims:$HOME/.npm-global/bin:$PATH"
npm config set prefix ~/.npm-global
```

This is idempotent — running `npm config set prefix` multiple times is safe.

## Why this happens

- **PEP 668** (Debian 13 / Bookworm+): Debian ships system Python packages exclusively via apt (`python3-<module>`). Direct pip usage is blocked to prevent breaking system Python. Venvs bypass this because they're user-owned.
- **Corepack isolation** (Node.js 20+ on Debian): npm is delegated to corepack, which is a Node.js package manager manager. The shim exists on disk but isn't on PATH. The `nodejs` package intentionally doesn't provide `npm` on PATH to avoid version conflicts with the npm shipped via the separate `npm` package.