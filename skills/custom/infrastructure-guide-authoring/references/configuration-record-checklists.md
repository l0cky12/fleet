# Configuration Record Checklists

Use these as a compact planning checklist when tailoring the general infrastructure configuration-record workflow to a specific NOMMA service. They are durable-fact prompts, not mandatory fields; omit sections that do not apply.

## PaperCut MF / Print Deploy

- **Identity and ownership:** service purpose, PaperCut MF/NG version/build, server FQDN/IP, Linux baseline, production/test status, application/technical/backup owners, vendor/license references.
- **Directory:** authentication source, directory connection, sync schedule, search bases, imported users/groups, username format, leaver/disabled-user behavior, service-account reference (never password).
- **Printing:** print servers, queues/shares, printer models/locations/assets, drivers, Print Deploy profiles, Intune app/assignment/filter/exclusion design, Mobility/Web/Find-Me/secure release dependencies.
- **Policy:** user/group permissions, quotas, color/duplex rules, cost centers, notifications, exceptions and expiry, admin roles and scope, scan/copy/SMTP integrations if used.
- **Platform dependencies:** HTTPS certificates and renewal owner, DNS/firewall/ports, database and application/data/log paths, storage thresholds, backup/restore and RPO/RTO, Wazuh/Zabbix checks, log retention, upgrade/rollback path.
- **Boundary:** keep individual print incidents, one-off client installs, routine service restarts, ordinary patches, per-device deployment results, and full logs in tickets/platform history. Update the permanent note for changes to deployment design, authentication, queues, security rules, recovery, or ownership.

## Linux Server

- **Identity/platform:** purpose, FQDN/IP/DNS, distro/version/kernel baseline, criticality, physical/Proxmox VM/LXC/Docker placement, host dependency and console path.
- **Network/access:** interfaces, VLAN/routes, host/upstream firewall, required ports/egress, SSH source networks, key/SSO model, root/password-login policy, sudo/admin groups, directory integration and access review.
- **Workload:** services/startup order, external dependencies, applications and versions, config/data/log paths, mounts/volumes, storage thresholds, certificates/reverse proxy, service accounts by name only.
- **Operations/recovery:** Wazuh/Zabbix monitoring, log forwarding/retention, patch method/window, backup scope/schedule/retention, restore test, RPO/RTO, recovery/rollback references, owners and escalation.
- **Boundary:** keep commands, diagnostic output, temporary symptoms, one-time package installs, routine patches/restarts, and incident timelines in tickets. Update the record for lasting path, service, network, access, backup, certificate, or recovery changes.

## Intune / Windows

- Enrollment and Autopilot flow, naming/handoff, shared-device behavior, owner and recovery escalation.
- Policy map: policy/profile type, durable purpose, assigned group intent, filter logic, exclusions and expiry/owner.
- Configuration-profile purpose and conflicts; compliance-policy purpose, noncompliance action, Conditional Access relationship, exception process.
- Update-ring design, pilot order, deadlines/restarts, user impact, rollback.
- BitLocker and LAPS authoritative recovery locations, required roles, and retrieval process; never keys/passwords.
- Local administrator model, LAPS relationship, elevation process, break-glass reference.
- Intune-versus-GPO ownership matrix and conflict-avoidance rule.
- **Boundary:** keep individual device failures, sync results, temporary assignments/exclusions, and deployment history in tickets/Intune reports; update the record when assignment design, policy ownership, recovery, or management boundaries change.

## Entra Administrative Units / RBAC

- AU display name/object ID, purpose, intended population/device boundary, direct versus dynamic membership, rule attributes/source/validation, exclusions.
- Role assignment matrix: assignee, exact role, AU scope, eligible/active/permanent type, activation/approval, role owner and review date.
- Help Desk allowed actions and explicit non-permissions; record exact `microsoft.directory/...` paths for custom-role permissions.
- Conditional Access dependencies/exclusions and the distinction between sign-in control and AU management scope.
- Break-glass account references, custody location, monitoring, test date, recovery path and owners; never credentials.
- Review checks: direct/group/PIM/tenant-scope paths, membership/rule behavior, least privilege, owners, and CA exclusions.

## Minimum Shared Sections

For any system, include at least:

1. Purpose, scope, criticality, and out-of-scope items
2. Technical/business/backup owners and authoritative source
3. Environment identifiers and baseline configuration
4. Scope, assignments, filters, exclusions, and exceptions
5. Dependencies and integrations
6. Security/access and secret-store references
7. Health verification checks and expected results
8. Troubleshooting first checks and escalation
9. Backup/restore, rollback, RPO/RTO where relevant
10. Configuration-level change history and review date

**Writing rule:** use placeholders until verified from the authoritative console/server/source. Keep the record short enough to maintain; link detailed runbooks, exports, tickets, and diagrams instead of duplicating them.
