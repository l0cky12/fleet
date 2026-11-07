#!/usr/bin/env bash
# Print a Markdown facts block for this Linux host. Paste the output into
# machines/<host>.md under "Hardware and OS", or run over SSH:
#   ssh <host> 'bash -s' < scripts/host-facts.sh
set -u

ver() { command -v "$1" >/dev/null 2>&1 && "$1" --version 2>/dev/null | head -1 || echo "not installed"; }
os=$(. /etc/os-release 2>/dev/null && echo "$PRETTY_NAME")
virt=$(systemd-detect-virt 2>/dev/null || echo unknown)
cpu=$(awk -F: '/model name/{print $2; exit}' /proc/cpuinfo | sed 's/^ *//')
mem=$(awk '/MemTotal/{printf "%.0f GiB", $2/1048576}' /proc/meminfo)
disk=$(df -h / | awk 'NR==2{print $2" total, "$4" free"}')
lan=$(ip -4 -br addr 2>/dev/null | awk '$1!~/^(lo|docker|br-|veth|tailscale)/{print $1" "$3}' | paste -sd ';' | sed 's/;/; /g')

cat <<EOF
<!-- host-facts.sh on $(hostname) at $(date -u +%Y-%m-%dT%H:%MZ) -->
| Fact | Value |
|---|---|
| Hostname | $(hostname) |
| OS | ${os} |
| Kernel | $(uname -r) |
| Virtualization | ${virt} |
| CPU | ${cpu} ($(nproc) threads) |
| Memory | ${mem} |
| Root disk | ${disk} |
| LAN | ${lan} |
| Claude Code | $(ver claude) |
| Codex | $(ver codex) |
| Grok | $(ver grok) |
| Hermes | $(ver hermes) |
| Docker | $(ver docker) |
| Node | $(ver node) |
| Python | $(ver python3) |
EOF
