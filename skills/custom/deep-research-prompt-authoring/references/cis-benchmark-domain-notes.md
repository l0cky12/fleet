# CIS benchmark domain notes for Intune/endpoint-management research prompts

## Enterprise benchmark vs Intune benchmark — do not conflate

CIS publishes separate benchmarks for **Windows 11 Enterprise** (GPO-model, for AD-domain-joined, Group-Policy-managed devices) and for **Microsoft Intune for Windows 11** (MDM-model, for Entra-joined, Intune-managed devices). These are distinct publications with different scope, rule numbering, and implementation guidance.

For an Intune-managed, Entra-joined fleet, the correct target is the **CIS Microsoft Intune for Windows 11 Benchmark**, NOT the CIS Windows 11 Enterprise Benchmark. The Enterprise benchmark produces invalid audit results when applied to Intune-managed devices.

If the user asks for "CIS Windows 11 Enterprise Benchmark code for Intune," the prompt should:
1. Note the redirect in the Scope section: "the Enterprise benchmark targets GPO-managed devices; the Intune benchmark is the correct target for Intune-managed fleets"
2. Research BOTH to confirm and document the distinction, but rank Intune-benchmark implementations first
3. Treat repos that implement the Enterprise benchmark via Intune hacks as a separate class

## Current CIS benchmark versions (as of Sep 2026)

- CIS Microsoft Intune for Windows 11: v5.0.0 (published June 2026)
- CIS Microsoft Windows 11 Enterprise: v5.0.1 (published March 2026)

Most open-source repos are 1-2 major versions behind (v3.0.1 or v4.0.0). Version currency is a ranking factor.

## CIS PDF acquisition for policy generators

The CIS Intune for Windows 11 Benchmark PDF is freely downloadable from cisecurity.org for non-commercial use, which covers K-12 school districts. The PDF is the required input for tools like CISPolicyCreator that generate Settings Catalog JSON from the specification.

- URL: https://www.cisecurity.org/benchmark/intune
- License: free for non-commercial (covers public K-12)
- Must be the Intune-specific PDF, not the Enterprise or Workstation benchmark PDF
- For Wazuh SCA policy authoring that audits Intune-managed Windows devices against CIS checks with verified registry paths, deployment via shared agent group, and SCA limitations for Intune auditing — see the `wazuh-monitoring` skill's "SCA Custom Policy Authoring" section.

## Key community tools

- **CISPolicyCreator** (JoeryVandenBosch) — v1.1.0, Python/PowerShell tool that reads the CIS Intune PDF and generates validated Settings Catalog JSON. Requires PowerShell 7, Python 3.11, and a Settings Catalog snapshot export from the user’s Intune tenant. Supports pre-build exclusions via AdministratorDecisionsPath. Output is unassigned policies.
