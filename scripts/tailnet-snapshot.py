#!/usr/bin/env python3
"""Regenerate machines/tailnet.md from the Tailscale admin API.

Needs a read-only API key in ~/.config/tailscale/api-key (or TS_API_KEY).
Falls back to `tailscale status --json` when no key is available, which
gives fewer fields (no client version, distro, or key expiry).
"""
import base64
import json
import os
import subprocess
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
KEY_FILE = Path.home() / ".config/tailscale/api-key"
LEFT_OUT_HOSTS = {"wazuh"}


def distro(d: dict) -> str:
    name, version = d.get("name", ""), d.get("version", "")
    return version if version.lower().startswith(name.lower()) else f"{name} {version}".strip()


def from_api(key: str):
    req = urllib.request.Request(
        "https://api.tailscale.com/api/v2/tailnet/-/devices?fields=all",
        headers={"Authorization": "Basic " + base64.b64encode(f"{key}:".encode()).decode()},
    )
    with urllib.request.urlopen(req, timeout=20) as r:
        devices = json.load(r)["devices"]
    return [
        {
            "host": d["name"].split(".")[0],
            "ip": d["addresses"][0],
            "os": d["os"],
            "distro": distro(d.get("distro") or {}),
            "client": d.get("clientVersion", "").split("-")[0],
            "online": d.get("connectedToControl"),
            "last_seen": d.get("lastSeen", ""),
            "key_expires": "never" if d.get("keyExpiryDisabled") else d.get("expires", "")[:10],
            "routes": ", ".join(d.get("enabledRoutes") or []),
        }
        for d in devices
    ]


def from_cli():
    status = json.loads(subprocess.check_output(["tailscale", "status", "--json"]))
    nodes = [status["Self"], *status["Peer"].values()]
    return [
        {
            "host": n["DNSName"].split(".")[0],
            "ip": n["TailscaleIPs"][0],
            "os": n["OS"],
            "distro": "",
            "client": "",
            "online": n.get("Online"),
            "last_seen": n.get("LastSeen", ""),
            "key_expires": "",
            "routes": ", ".join(n.get("PrimaryRoutes") or []),
        }
        for n in nodes
    ]


def main():
    key = os.environ.get("TS_API_KEY") or (KEY_FILE.read_text().strip() if KEY_FILE.exists() else "")
    rows = [r for r in (from_api(key) if key else from_cli()) if r["host"] not in LEFT_OUT_HOSTS]
    rows.sort(key=lambda r: r["host"])
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "# Tailnet snapshot",
        "",
        f"Generated {now} by `scripts/tailnet-snapshot.py` ({'admin API' if key else 'tailscale CLI'}). Rerun it to refresh.",
        "",
        "| Host | Tailscale IP | OS | Distro | Client | Online | Last seen | Key expires | Routes |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        page = REPO / "machines" / f"{r['host']}.md"
        host = f"[{r['host']}]({page.name})" if page.exists() else r["host"]
        online = "yes" if r["online"] else "no"
        lines.append(
            f"| {host} | {r['ip']} | {r['os']} | {r['distro']} | {r['client']} | {online} "
            f"| {r['last_seen'][:16].replace('T', ' ')} | {r['key_expires']} | {r['routes']} |"
        )
    (REPO / "machines" / "tailnet.md").write_text("\n".join(lines) + "\n")
    print(f"wrote machines/tailnet.md ({len(rows)} devices)")


if __name__ == "__main__":
    main()
