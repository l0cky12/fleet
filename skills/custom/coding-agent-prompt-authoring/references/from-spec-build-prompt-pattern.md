# From-Spec Build Prompt Pattern

Authoritative reference from the Resonance Ledger build-prompt session (2026-09-03).

## Context

A greenfield Next.js + PostgreSQL application ("Resonance Ledger") built from a 23-section, 100 KB product + technical specification document. The spec was provided as a .docx file and covered architecture, functional requirements (44 Must/Should/Could), database schema (13 tables), API endpoints (~20), Docker Compose, deployment scripts, security controls, 32 test cases, and 18 acceptance criteria. Every design decision was embedded in the spec — no grill-me session was needed.

The challenge was: extract the closed decisions from that spec, present them to a coding agent in a way that prevents re-litigation and scope drift, while keeping the prompt itself lean (not embedding 100 KB of spec).

## Extracted design decisions table

The full table in the prompt was extracted by reading every section of the spec sequentially and picking off closed decisions, then organizing them into a grid the implementer can scan in seconds:

| Decision | Value |
|---|---|
| Product | Resonance Ledger — self-hosted Spotify listening-history + analytics |
| Web framework | Next.js App Router, React, strict TypeScript |
| Styling | Tailwind CSS + small accessible primitives |
| Runtime | Node.js 24 LTS, pinned version/digest |
| Database | PostgreSQL 18 (pinned major.minor), Prisma + Prisma Migrate |
| Durable store | PostgreSQL ONLY — no Redis in MVP |
| Validation | Zod at env, OAuth, API, and worker boundaries |
| Charts | Apache ECharts, client-only, with ARIA + HTML table alternatives |
| Logging | Pino structured JSON, redaction, request IDs |
| Tests | Vitest, React Testing Library, Playwright, Testcontainers/Compose, MSW |
| Packaging | Multi-stage Dockerfile (6 named stages) |
| Orchestration | Docker Compose v2: 3 long-running (postgres/app/worker) + 1 one-shot (migrate); app loopback-bound; postgres internal-only |
| Auth | Spotify OAuth Authorization Code; scopes user-read-recently-played + user-read-private ONLY; link by immutable account_id |
| Sync | 3-min interval (60–900 configurable), 30s worker tick, Postgres leases, 5-min cursor overlap, ≤10 pages / ≤500 items per run |
| Dedupe | Database: unique (spotify_account_id, track_id, played_at) + ON CONFLICT DO NOTHING |
| Retention | Finite, default 730 days, disclosed privacy policy; deletion within 5 days of disconnect |
| Metric naming | "Estimated listening time" everywhere; tooltip explaining Spotify provides no actual played milliseconds |
| Tokens | AES-256-GCM envelopes with versioned keys; TOKEN_ENCRYPTION_KEY never in DB or image |
| Sessions | Opaque token, SHA-256 hash stored; cookie __Host-resonance_session (Secure/HttpOnly/SameSite=Lax/Path=/, no Domain) |
| Deployment | One Linux server behind HTTPS reverse proxy (operator-provided, not a Compose service) |

## Spec section reference map

The prompt referenced spec sections rather than re-stating their content:

| Prompt section | Spec sections used |
|---|---|
| Ground rules / no scope creep | §23 MVP boundary |
| Fixed Design Decisions | §1 (overview), §6 (OAuth/tokens), §7 (sync), §8 (schema), §10 (stack), §12–13 (Docker), §16 (env vars), §17 (security) |
| Architecture Requirements | §8 (database), §9 (API), §3 (pages), §4–5 (dashboard/analytics), §11 (repo structure), §14–15 (deploy/backup scripts) |
| Testing and Verification Gate | §19 (tests T-001–T-032), §20 (deployment checklist), §21 (AC-001–AC-018), §22 (phases and exit criteria) |
| Deliverables | §11 (repo tree), §22 Phase 10 lists |

## How the prompt used spec section numbers

Instead of rewriting the schema in the prompt, it said:

> Database: §8 — all 13 tables, enums, external_key rules (spotify:<id> / local:<sha256(...)>), UUID PKs, timestamptz UTC, cascade/isolation rules, Prisma logical schema as the starting point plus the native constraints the spec says migrations must add.

Instead of writing the sync process, it said:

> Sync worker: §6–7 — recently-played polling, origin-validated next URLs, sort by played_at, transactional unit, lease acquisition, Retry-After handling, exponential full-jitter backoff, NEEDS_REAUTH on invalid_grant, durable probable_gap detection.

This works when the spec is provided to the implementer as a read-accessible file. For prompt-only environments (e.g. a text-only coding agent), the relevant spec content must be pasted as a separate block alongside the prompt.

## Key decisions about prompt structure

1. **Decisions table goes before Architecture Requirements.** The implementer needs to know the non-negotiables before designing the system. In the grill-me variant the decisions are after Ground Rules; this variant keeps the same order.
2. **Spec section references, not rewrites.** A 100 KB spec that defines exact cookie names and Docker service hierarchies should be referenced, not duplicated. This keeps the prompt under ~200 lines.
3. **Spotify-platform-specific constraints are explicitly called out.** The spec's critical product guardrails (50-item cap, no played milliseconds, 6-month refresh token expiry, Development Mode limits, data minimization obligations) are too easy to miss if buried in section 6. Pull them into the prompt as a visible block.
4. **Non-waivable items are flagged.** The prompt calls out that OAuth, tenant isolation, duplicate prevention, token secrecy, deletion, migrations, and backup recoverability cannot be waived. This prevents creative "we tested what we could" acceptance reporting.

## Variation points

- **Spec format**: .docx → extract via unzip+XML (see docx-extraction.md reference); PDF → use web_extract or a PDF tool; HTML → web_extract. Always convert to plain text before section-by-section reading.
- **Spec size**: For specs under 5 sections, the full content can be embedded in the prompt. For specs over 10 sections, use the section-reference pattern above.
- **Spec missing sections**: If the spec doesn't define tests, ACs, or Docker, the prompt writer must fill those from the same closed decisions. The from-spec variant becomes the grill-me variant for those missing sections.
- **Companion verification prompt**: When the spec has a full test/AC table, the companion verification prompt can map 1:1 to spec IDs — making it much tighter than a grill-me-derived verification prompt.
