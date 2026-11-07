# Action1 Update Rings — Dual-Cadence Approach

A proven K-12 structure for Action1 patch management with two separate automation policies keyed to update type.

## Architecture Overview

| Automation | Update Types | Hold Cadence | Scope |
|---|---|---|---|
| **Security Updates** | `Security updates` | 1-week rings | Fast — Patch Tuesday CVEs |
| **Regular Updates** | `Regular updates` + `Critical updates` + `Update rollups` | 2/4-week rings | Slow — stability/bug fixes |

Excluded from both: **Drivers** and **Feature updates** (feature updates handled separately as manual deployments).

## Ring Structure

Both automations use the same 4-ring topology with different time constants.

### Security Cadence

| Ring | Timing | Devices |
|---|---|---|
| **Ring 0** | Approve immediately | IT |
| **Ring 1** | 1 week after Ring 0 | Pilot devices (2x 5550, 2x P-3000, etc.) |
| **Ring 2** | 2 weeks after Ring 1 hits 80% success | 25% of staff — no admins |
| **Ring 3** | 2 weeks after Ring 2 hits 80% success | Everyone else |

### Regular Cadence

| Ring | Timing | Devices |
|---|---|---|
| **Ring 0** | Approve after 2-week hold | IT |
| **Ring 1** | 4 weeks after Ring 0 | Pilot devices |
| **Ring 2** | 4 weeks after Ring 1 hits 80% success | 25% of staff — no admins |
| **Ring 3** | 4 weeks after Ring 2 hits 80% success | Everyone else |

## Implementation Approach

Build each ring as an **automation policy** in Action1 using "From previous (inner) update ring" as the deployment source. Do NOT use a single Automatic Approval policy — create one policy per ring per cadence, daisy-chained.

### Ring chaining structure

Each ring pulls from the previous ring's policy as its inner ring source:

| Ring | Security inner ring | Regular inner ring |
|------|--------------------|--------------------|
| R0 | (standalone — approve immediately) | (standalone — hold then approve) |
| R1 | R0 security policy | R0 regular policy |
| R2 | R1 security policy | R1 regular policy |
| R3 | R2 security policy | R2 regular policy |

### Action1 Configuration Settings

#### Updates to deploy section
- **Source:** `From previous (inner) update ring`
- **Inner ring:** Select the previous ring's policy for this cadence (e.g. R2 security → R1 security policy)
- **Deploy after:** `7 days` (security) or `21 days` (regular) in inner ring
- **Success rate threshold:** `80 percent` — NOT 70%. The plan gate is 80%; 70% is too loose.

#### Update approval options section
- **Option:** `Do not require approval: deploy all matching non-declined updates`
- **Delay since release:** `0 days` — the ring delay (7d/21d from inner ring) already controls timing. Stacking a release delay doubles the wait.
- **Automatically approve for the current organization:** UNCHECKED. Checking this approves updates org-wide, bypassing the ring chain entirely.

#### Endpoint groups
- Name convention: `WIN 11 - RING <N> - <description>` (e.g. `WIN 11 - RING 2 - Staff 25%`)
- **No device overlap between groups** — a device in two rings gets the update from whichever policy fires first, defeating staging.
- Ring 0: IT and test devices
- Ring 1: pilot devices (Dane, Miles, 2-4 representative endpoints)
- Ring 2: 25% of remaining staff (~26 machines on a 104-device fleet)
- Ring 3: everyone else not in Ring 0/1/2

#### Schedule
- **Frequency:** Weekly
- **Days:** Saturday + Sunday
- **Time:** Off-hours (1:00–2:00 AM) — NOT 1:00 PM (daytime reboots hit staff mid-lesson)
- **Timezone:** Local Endpoint Time
- **Completion deadline:** 24 hours (devices offline over the weekend catch up when they reconnect)

#### Exclusions (set on R0, inherited via chain)
- **Drivers** — excluded from all rings
- **Feature updates** — excluded from all rings (deployed as separate manual rollout per semester)

### Effective worst-case timing

Security: R0 (immediate) → R1 +7d → R2 +7d → R3 +7d = ~3 weeks max
Regular: R0 → R1 +21d → R2 +21d → R3 +21d = ~9 weeks max

### Ring naming for Action1 automations

```
Security:
  WIN 11 - RING 0 - Security Updates ONLY
  WIN 11 - RING 1 - Security Updates ONLY
  WIN 11 - RING 2 - Security Updates ONLY
  WIN 11 - RING 3 - Security Updates ONLY

Regular:
  WIN 11 - RING 0 - Regular updates + Critical updates + Update rollups
  WIN 11 - RING 1 - Regular updates + Critical updates + Update rollups
  WIN 11 - RING 2 - Regular updates + Critical updates + Update rollups
  WIN 11 - RING 3 - Regular updates + Critical updates + Update rollups
```

## Update Type Reference (Action1 — matches Microsoft terminology)

| Type | What it is | Ring-Lane |
|---|---|---|
| Regular update | Non-security fix — bugs, stability, features. No CVE. | Regular |
| Security update | Patches a security vulnerability (Critical/Important/Moderate/Low). | Security |
| Definition update | Defender signature updates. Tiny, daily, low-risk. | Security (or always-approve) |
| Update rollup | Tested cumulative bundle of hotfixes + security/critical updates. | Regular |
| Critical update | Broad-impact non-security fix (data loss, crash). | Regular |
| Feature update | Windows version upgrades (e.g. 23H2 → 24H2). Large changes. | **Manual only** |
| Driver | Hardware driver updates. | **Excluded** |

## Scope & Exclusion Notes

- **No driver updates** via rings — too risky for auto-deploy in a K-12 fleet.
- **Feature updates** handled as a separate manually-triggered rollout per semester/cycle, not on any auto-approval cadence.
- Autopilot/Entra-joined devices use the same ring model — Action1 routes by endpoint group regardless of join type.