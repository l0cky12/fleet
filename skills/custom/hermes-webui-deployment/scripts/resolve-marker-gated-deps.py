#!/usr/bin/env python3
"""
Resolve hermes-agent pyproject dependency installation failure caused by
python_version markers that exclude the container's Python 3.12.

Usage: runuser -u hermeswebui -- /app/venv/bin/python resolve-marker-gated-deps.py

Reads the staged agent source pyproject.toml, evaluates each dependency's marker
with python_version overridden to 3.14, and pip installs the qualifying packages.
Packages already in the venv are skipped idempotently.
"""

import sys, tomllib, subprocess, textwrap
from packaging.markers import default_environment, Marker

PYPROJECT = "/app/hermes-agent-src/pyproject.toml"


def marker_gated_deps(pyproject_path: str) -> list[str]:
    """Return dependency strings whose only blocker is python_version < 3.14."""
    with open(pyproject_path, "rb") as f:
        deps = tomllib.load(f)["project"]["dependencies"]

    installable = []
    for dep in deps:
        req = str(dep)
        parts = req.split(";", 1)
        pkg = parts[0].strip()

        if len(parts) == 1:
            # No marker at all — would install on any Python version (already installed),
            # including it is harmless (pip skips satisfied requirements).
            installable.append(pkg)
            continue

        raw_marker = parts[1]

        # Test with real environment but python_version=3.14
        env = default_environment()
        env["python_version"] = "3.14"
        env["python_full_version"] = "3.14.0"

        if Marker(raw_marker).evaluate(env):
            # Would be installed on Python 3.14 — include so pip adds it now
            installable.append(pkg)

    return installable


def main() -> None:
    pkgs = marker_gated_deps(PYPROJECT)
    if not pkgs:
        print("No marker-gated deps to install.")
        return

    print(f"Installing {len(pkgs)} deps from pyproject (only those blocked by python_version marker)...")
    result = subprocess.run(
        [sys.executable, "-m", "pip", "install", "-q"] + pkgs,
        capture_output=True, text=True, timeout=300,
    )
    stdout = result.stdout.strip()
    stderr = result.stderr.strip()

    if stdout:
        # pip writes to stderr in -q mode for its progress; only stdout for pip 25+
        print(stdout[:1200])
    if stderr and "WARNING" not in stderr and "already satisfied" not in stderr.lower():
        print(stderr[:1200])

    if result.returncode != 0:
        print(f"pip install failed (code {result.returncode}).", file=sys.stderr)
        sys.exit(1)

    # Confirm key imports work
    print("Verifying core imports...")
    try:
        import exec as _  # noqa: F401 — module that imports dotenv/ruamel/psutil first
        from run_agent import AIAgent as _
        print("OK: from run_agent import AIAgent succeeds.")
    except Exception as e:
        print(f"FAILED: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
