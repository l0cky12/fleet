# Triaging a failing suite under a "make the tests pass" gate

Session detail for the "commit-and-push WIP under a build/test gate" work,
where the delegated scope is "complete the unfinished WIP so `npm run build`
exits 0 and `npm run test` is green." The failing tests are the spec — but
only some of them describe *implementable* gaps. Sort every failure before
writing code.

## The three buckets

1. **Code-completeness gap** — the test imports/asserts an export, function, or
   route that simply does not exist yet (`TypeError: X is not a function`,
   `Module '...' has no exported member 'Y'`). This is real, in-scope work.
   Implement it to the test's signature.
2. **Environment gap** — missing `.env`, unreachable DB, missing credentials.
   Report; do not code against it.
3. **Test↔design contradiction** — the test demands a shape that cannot be
   produced without violating an explicit constraint. Two recurring sub-patterns
   (both seen in the NOMMA audit-log handoff):

   **3a. Mutually-exclusive schema fragments against a protected file.** A test
   asserts raw schema substrings in `init.sql` AND a migration, e.g. expecting
   `CREATE EXTENSION pgcrypto`, `id UUID PRIMARY KEY DEFAULT gen_random_uuid()`,
   `actor_id UUID NOT NULL`, `action ... CHECK (action ~ '^[a-z0-9._-]{1,80}$')`,
   `outcome ... ('success','failure')`, and specific index names — while the
   protected migration is a different design: BIGSERIAL id, `actor_identifier`,
   `outcome ('success','failure','partial')`, `error_message`, different index
   names. The strings are mutually exclusive; they can never both be in one file.
   When the files are flagged "never modify" (idempotent prod migrations,
   `init.sql`), the test is unsatisfiable without forbidden edits.

   **3b. Two sibling tests pin mutually-exclusive versions of the same function.**
   A *passing* integration test locks one contract (e.g. `writeAuditEvent`
   inserts 7 columns `actor_role/actor_identifier/...`, matching the real table),
   while a *new failing* unit test demands an 8-column insert with a different
   `actor_id` + slugified `action`. They cannot both be satisfied by one
   function; the "fix" for the new test writes to a column that does not exist.
   The passing integration test + real schema are the source of truth for the
   production shape.

## Correct action for a bucket-3

- Implement every satisfiable bucket-1 item so the build is green and the
  failing count drops to the irreducible minimum (e.g. 23 → 2).
- Confirm the residual failures are ONLY the contradictions — re-run the suite
  and show `Tests  N failed | M passed` plus the exact names.
- Return `status: blocked`, naming each contradiction and why: satisfying it
  requires editing a protected migration/`init.sql` or weakening a test, both
  prohibited. State explicitly that you did **not** commit or push.
- Do NOT weaken/delete test assertions, do NOT rewrite `init.sql`/migrations,
  do NOT contort runtime code to a non-existent schema column, even though each
  of those would independently turn the suite green. A green-by-weakening suite
  is a false completion and worse than an honest blocked.

## Concrete evidence pattern

Verify the build and suite exactly, then quote the tails:

```bash
node node_modules/typescript/bin/tsc -b && echo "tsc_exit=$?"
node node_modules/vite/bin/vite.js build 2>&1 | tail -6
node node_modules/vitest/vitest.mjs run --reporter=basic 2>&1 | grep -E "×|Tests |Test Files |FAIL "
# capture: "Test Files  2 failed | 19 passed (21)" / "Tests  2 failed | 174 passed (176)"
```

Report the delta (`23 failing | 153 passing` → `2 failing | 174 passing`) as
evidence of the satisfiable work completed, then enumerate the two blocked
tests with their one-paragraph contradiction. Do not touch `~/.ssh/config` to
fix a missing `git push` host alias without explicit approval.
