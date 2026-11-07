---
name: entra-conditional-access
description: "Use for safe Entra Conditional Access design and triage."
version: 1.0.0
author: Hermes Orchestrator
license: MIT
metadata:
  hermes:
    tags: [entra, conditional-access, named-locations, network, vpn, report-only]
---

# Entra Conditional Access

## When to use

Use for Entra Conditional Access licensing questions, geo/network sign-in restrictions, named locations, report-only pilots, What If validation, and login blocks caused by policy assignments.

## Core boundaries

- Treat all tenant changes as security-sensitive. Research and simulate first; require explicit user approval before creating, enabling, or editing a policy.
- Verify current portal labels, license requirements, and limits against Microsoft Learn before recommending a configuration.
- Never assume a named location proves a user's physical location.
- Always protect emergency access: maintain and exclude at least two cloud-only emergency accounts from policies that block or restrict sign-in.

## Network and location rules

1. **P1 supports standard Conditional Access location conditions.** P2 is needed for risk-based user/sign-in-risk policies, not a normal named-location block rule.
2. Named-location designs use either **Countries/Regions** or explicit public **IPv4/IPv6 CIDR ranges**. Do not claim they provide a U.S. state/province selector: country/region controls do not natively implement a Louisiana/Mississippi-only rule.
3. Conditional Access sees the public egress IP. A VPN, proxy, or secure web gateway changes the IP Entra evaluates. There is no reliable native Conditional Access condition for “block all VPN connections.”
4. An IP allow-list is appropriate only for organization-controlled networks: include `Any location`, exclude a named location containing approved public IPv4 and IPv6 CIDRs, and use **Block access**. It blocks all other egress paths, including most commercial VPN exits, but it does not prove physical location and cannot distinguish every VPN.
5. Do not mark a named IP location **trusted** unless it is genuinely organization-trusted. Maintain both IPv4 and IPv6 range coverage.

## Safe rollout procedure

1. Confirm business intent: approved organization networks versus physical location. State explicitly when Conditional Access cannot satisfy the latter.
2. Inventory and validate every approved public egress CIDR, its owner, and its change process. Account for remote workers, mobile users, guests, service accounts, workload identities, and VPN/proxy egress.
3. Create the scoped policy with a pilot group first; exclude emergency accounts.
4. Set it to **Report-only**. Use **What If** for the following runs:
   - Emergency/break-glass account from any IP → nothing applies
   - Normal user from an explicitly blocked IP → block policy applies as report-only
   - Normal user from an allowed path (campus egress) → not applied
   - Normal user from a whitelisted country IP → not applied

   **What If pitfalls:** An IP + declared Country must agree (if the tool geolocates the IP to the US but you set Country to Australia, it errors). A cloud app such as **Office 365 Exchange Online** is required under Target resource — leaving it blank produces "must choose at least one cloud app."

5. Review real sign-in logs, including the **Report-only** policy result, for at least a week. What If is not a substitute for live pilot validation.
6. **Before** requesting approval to flip a Require-MFA policy On: audit MFA enrollment state via Sign-in logs or the MFA enrollment dashboard. A user without a registered second factor is locked out the moment Require-MFA activates — they cannot sign in to register one retrospectively.
7. When deploying multiple policies together (e.g. block + MFA-tier), flip the MFA-grant policy On **first**, then the block policy after confirming MFA works. MFA failures are recoverable helpdesk calls; block failures are lockouts with no self-service recovery path.
8. Request explicit approval before changing any policy to **On**.  
9. **Post-deployment cleanup:** after the pilot verifies, delete any old broken policy copies and orphaned named locations not referenced by active policies. Confirm nothing references them first — a named location with linked policies will show a dependency warning at deletion time.

## Troubleshooting an apparent location/VPN block

- Check the sign-in log and Conditional Access result before diagnosing. Do not infer the responsible policy from a login failure alone.
- Compare the observed public IP with the intended named-location CIDRs and account for VPN/proxy exit IPs.
- Check both IPv4 and IPv6 egress paths and whether the assignment/exclusion applies to the identity and resource.
- Never advise disabling a policy as a first step. Preserve emergency account access and use report-only/What If for safe diagnosis.

## Official sources

- Conditional Access overview: https://learn.microsoft.com/en-us/entra/identity/conditional-access/overview
- Network assignment conditions: https://learn.microsoft.com/en-us/entra/identity/conditional-access/concept-assignment-network
- Block access by location: https://learn.microsoft.com/en-us/entra/identity/conditional-access/howto-conditional-access-policy-location
- Plan a Conditional Access deployment: https://learn.microsoft.com/en-us/entra/identity/conditional-access/plan-conditional-access
- What If tool: https://learn.microsoft.com/en-us/entra/identity/conditional-access/what-if-tool
- Emergency access accounts: https://learn.microsoft.com/en-us/entra/identity/role-based-access-control/security-emergency-access

## Pitfalls

- Treating country/region matching as state-level geographic enforcement.
- Entra 403 on a device: test cross-device access first; `dsregcmd /refreshprt` is the safe fix — never `/leave`. Issue Windows CMD commands, not bash/rm, when working on the Windows host itself.
- Claiming an IP allow-list blocks every VPN or validates physical presence.
- Forgetting IPv6 CIDRs when using IP-range named locations. Country-based exclusions (Countries/Regions under Exclude) do not need IPv6 CIDRs — Microsoft's geo-IP covers IPv6 automatically.
- Country selected on the Include tab instead of Exclude inverts the policy. Include must be **Any location** for a geo-block; the country belongs in Exclude. A foreign IP showing "no match" in What If means the country is on the wrong side.
- The location-condition picker produces "With 'Selected locations' you must choose at least one location." when Select is clicked with nothing ticked. Some tenants show a Countries/Regions tab inline in the picker; switch to it and tick a country before clicking Select. Other tenants (particularly those using the renamed **Network** condition) only list Named locations — the inline country tab is absent. In that case, create a **Countries/regions location** under Named locations first (tick the country, leave "include unknown" unchecked), then select that Named location in the picker.
- What If tool requires a cloud app under Target resource — "Cloud app, actions, or authentication context selection required" means none was chosen. IP and Country fields must match (the tool geolocates the IP and errors if the declared Country disagrees).
- Enabling a tenant-wide block before a report-only pilot and emergency-account exclusion.
- Flipping a Require-MFA policy On without first auditing whether users have registered a second factor — unregistered users are locked out with no sign-in path to fix it.
- Deploying a block policy before its companion MFA-grant policy. Flip MFA first (soft failure), block second (hard failure), so every user has a working MFA fallback before the block goes live.
- Confusing a proxy/VPN exit IP with a person's real location.
