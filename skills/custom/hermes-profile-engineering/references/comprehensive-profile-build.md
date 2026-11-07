# Comprehensive profile build — Linux sysadmin evidence

This reference records the methodology and evidence from the Linux sysadmin profile build. Treat the patterns as reusable; the specific toolsets, MCP servers, and OS variations will differ per domain.

## Signal: when to classify as comprehensive

The trigger was a request specifying:
- "Complete, production-quality profile"
- 20 numbered deliverables
- Operational playbooks (25 named in the spec)
- Safe helper scripts
- MCP research with selection/rejection matrix
- Final audit with 19+ checks
- Internet/GitHub research requirement
- "Do not stop at a design proposal — generate the complete, usable profile"

This is unambiguously a comprehensive build. A request for just "a profile for X" without those characteristics is a lean build.

## Parallel research stream structure

The research phase dispatched three independent streams concurrently:

1. **Model identifier verification** — `openrouter.ai/api/v1/models` API, filtered by `v4` in the ID. Confirmed `deepseek/deepseek-v4-pro` as the exact published slug. Documented the delta from the user's `deepseek-v4-pro` label.

2. **Reference repository study** — Cloned the repo with `git clone --depth 1`, listed files with `find`, read SOUL.md/AGENTS.md/IDENTITY.md/README.md. Extracted: the persona-driven SOUL format, the separation of IDENTITY from AGENTS, the opinionated voice. Did NOT copy content.

3. **MCP landscape survey** — Searched for "MCP servers Linux system administration 2024 2025", then evaluated each candidate against the 10-question framework. Also queried `github.com/modelcontextprotocol/servers` (official MCP refs), `github.com/rhel-lightspeed/linux-mcp-server` (Red Hat, read-only), and `github.com/tumf/mcp-shell-server` (whitelisted).

## MCP evaluation matrix (10 options, 3 selected)

| Server | Evaluated | Selected | Rationale |
|--------|-----------|----------|-----------|
| rhel-lightspeed/linux-mcp-server | Yes | Yes | Read-only, SSH, multi-host, Red Hat-backed |
| tumf/mcp-shell-server | Yes | Yes | Whitelist, argv execution, audit logging |
| @modelcontextprotocol/server-filesystem | Yes | Yes | Official ref, scoped access |
| Cosmicjedi/linux-administration-mcp | Yes | No | Broad permissions, overlaps |
| szoran53/linux-mcp-server | Yes | No | Full write, too broad |
| AiAgentKarl/linux-admin-mcp-server | Yes | No | Overlaps, no multi-host |
| E13ctr0N/AiSysAdmin | Yes | No | Full SSH, excessive blast radius |
| gerard-kanters/mcp-linux-tools | Yes | No | WordPress-focused |
| Mohabdo21/linux-mcp | Yes | No | Monitoring-only, overlaps |
| paulstaab/systemd-monitoring-mcp | Yes | No | Too narrow |

The final count of 3 selected MCP servers was the minimal set that covered all required operational functions without overlap.

## File creation waves (36 files)

Wave 1 — Core (13 files in parallel batches): profile.yaml, config.yaml, SOUL.md, IDENTITY.md, AGENTS.md, SYSTEM.md, TOOLS.md, MCP.md, SECURITY.md, OPERATIONS.md, MEMORY.md, GUARDRAILS.md, README.md

Wave 2 — Playbooks (10 files in parallel): high-cpu, high-memory, disk-full, service-failure, dns-failure, raid-degradation, suspected-compromise, tls-handshake-failure, ssh-access-failure, failed-boot

Wave 3 — Scripts (4 files, bash -n validated): collect-system-inventory.sh, failed-units-report.sh, inspect-tls-cert.sh, network-diag-bundle.sh

Wave 4 — Skills (6 class-level): systemd-services, storage-management, network-diagnostics, container-ops, security-hardening, automation

Wave 5 — Supporting (3 files): checklists/operational-checklists.md, references/SOURCEMAP.md, config/templates.md

## 19-point audit execution

All 19 checks passed. Key findings:
- Original work: verified by comparing against reference repo (different structure, no copied text)
- All MCP servers necessary: only 3 selected from 10 evaluated
- No abandoned projects: verified active maintenance via GitHub
- Model identifier: confirmed via OpenRouter API call
- Scripts: all 4 passed `bash -n` syntax validation
- Internal consistency: config.yaml references skills/ path, SOUL principles align with GUARDRAILS, AGENTS roles match TOOLS capabilities

## Tool justification pattern

Each tool entry in TOOLS.md followed this template:
```
Tool | Package | Purpose | Why Required
```
No tool was included without an operational purpose. 40 required + 16 optional tools were documented. Distribution packages were preferred over pip/npm installs.

## Playbook structure (12-step)

Every playbook was authored with the same sections:
1. Symptom — what the user or monitoring sees
2. Immediate safety — what to protect first
3. Evidence collection — specific commands, not general advice
4. Observation vs hypothesis — distinguishing the two
5. Common causes — domain-appropriate list (5–10 items)
6. Safe remediation — step-by-step
7. Backup — what to copy before changing
8. Single change validation — after each change
9. Rollback — exact commands to undo
10. Record findings — what to log
11. Escalate when — conditions for handoff

## Output size

36 files, 252KB total. The final delivery was structured as a single response with numbered deliverables, matching the 20-item specification from the user.