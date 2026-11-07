# Evidence-Grading Patterns for Infrastructure Guides

A pattern for anchoring infrastructure-guide claims at explicit, inspectable confidence levels — so the reader (and the next agent editing the guide) knows exactly what is vendor-verified, what is practitioner-informed, and what is unverified speculation.

## The Three-Tier Evidence Legend

Place this at the top of any guide that makes claims about platform behavior, configurable settings, or tool capabilities:

```
- <mark style="background:#ff6b6b">Critical</mark> — Confirmed by official vendor documentation (Action1 docs or Microsoft Learn). Authoritative.
- <mark style="background:#ffd43b">Important</mark> — Strong practitioner consensus or credible third-party analysis, not confirmed in vendor docs.
- <mark style="background:#a5d8ff">Notable</mark> — Single source, plausible but unverified, or speculative. May inform decisions but should not drive them alone.
```

This reuses the same `<mark>` color scheme the vault-note-capture skill uses, but with different semantics — evidence confidence rather than reader priority.

## Citation Anchoring

Every claim gets: `[Source: <URL>, accessed <YYYY-MM-DD>]`.

**Do:**
```
Action1's real-time missing update detection runs every few minutes. [Source: https://www.action1.com/documentation/create-patch-management-policy/, accessed 2026-09-01]
```

**Do not:**
- Cite a source URL without an access date
- Cite a generic domain (e.g., `action1.com`) — cite the specific page path
- Cite something you think you remember without verifying

## UNVERIFIED Label

When a claim about a platform feature sounds plausible and may even be documented somewhere, but you could not confirm it in vendor docs with the tools available:

```
The setting is at Settings > Updates > Catch-up. UNVERIFIED: exact path not confirmed in docs.
```

Use UNVERIFIED prominently — bold or caps — not buried in prose. These are the signals a future reader (or agent) should investigate in the live environment.

## Confidence Tiers in Practice

| Claim type | Label | Example source |
|---|---|---|
| Feature behavior from vendor's own doc | <mark style="background:#ff6b6b">Critical</mark> | Microsoft Learn, Action1 docs, vendor KB |
| Widely-reported behavior, no vendor doc found | <mark style="background:#ffd43b">Important</mark> | Practitioner blogs, community forums, r/sysadmin |
| A single source, plausible but unconfirmed | <mark style="background:#a5d8ff">Notable</mark> | One forum post, speculative, suspected but unverified |
| Sound like it should work, can't find docs | UNVERIFIED | — |

## The "Open Questions Only the Live Environment Can Answer" Pattern

End complex cross-platform guides with a numbered list of questions that cannot be resolved from documentation alone — they require hands-on testing in the actual tenant or environment:

```
### Open Questions Only the Live Tenant Can Answer

1. Does setting X actually produce behavior Y on a real device?
2. Does agent A install successfully on the specific image (including security software Z)?
3. Does policy conflict between tool A and tool B manifest in practice?
```

This pattern serves two purposes: (a) it protects the agent from asserting unverified claims, and (b) it gives the reader a precise test list for the implementation phase.

## The Coexistence / Ownership Table Pattern

When two management tools cover overlapping update classes:

| Update Class | Owned By | Rationale |
|---|---|---|
| [Class A] | Tool X | [reasoning with citation] |
| [Class B] | Tool Y | [reasoning with citation] |

This forces explicit decisions about which tool owns what, preventing race conditions and double-management. Mark each cell's confidence per the three-tier system.

## The "Verify in UI Checklist" Pattern

End deployment guides with a flat checklist of UI settings to confirm, one checkbox per setting. Each item is a direct actionable: "Confirm X is set to Y." This converts the guide's recommendations into a verification protocol the operator can run through in the console.

## When to Use This Pattern

This pattern applies when:
- The guide makes claims about two or more platforms that interact (e.g., Intune + Action1, Wazuh + Zabbix, PaperCut + ADCS)
- Any claim is based on documentation rather than personal hands-on experience
- The guide recommends a configuration that involves a hard-to-reverse setting (e.g., "Deactivate updates in Windows settings" which persists after agent removal)
- The guide will be used by another operator who wasn't involved in the design conversation