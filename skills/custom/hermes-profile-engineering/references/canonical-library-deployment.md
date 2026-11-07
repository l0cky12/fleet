# Canonical/Profile Skill-Library Deployment

Use this receipt pattern when a reusable class-level library must be shared with an existing profile.

## Required invariants

- Maintain one canonical directory per class under the shared resource root.
- Deploy the canonical directory to each explicitly assigned profile; do not author profile-specific forks.
- Preserve unrelated profile files. Do not use destructive synchronization against a populated skills tree.
- Leave `skills.external_dirs: []` unless an external directory is explicitly required and verified.
- Keep unrelated installed skills present when preservation is required, but compute their declared frontmatter names and disable them explicitly so the effective enabled set is exactly the requested allowlist.

## Receipt

Record, for every skill: canonical path, assigned profile paths, source repository and verified learn path, source-path substitutions, create/update/conflict status, line/reference counts, and canonical/profile checksums.

For source repositories, record requested paths that were missing separately from verified fallback paths. Never silently replace an unavailable requested source with an assumed location. The fallback is valid only after checking that the actual directory exists.

## Verification sequence

1. Parse every `SKILL.md` frontmatter and enforce name, description, body, size, scope, approval, validation, rollback, and reference limits.
2. Compare each deployed directory recursively with the canonical directory and compare file checksums; directory existence alone is insufficient.
3. Run profile-scoped `config check` and `skills list`; assert the effective enabled names equal the requested six (or the task's exact allowlist).
4. Run one harmless preloaded smoke query and capture its exit code separately from configuration validation.
5. Write the final receipt into the learning workspace before archival.
6. Archive only after all prior checks pass; then assert the original workspace is absent and the archive contains the recorded sources and receipt.

## Common failure modes

- A successful copy followed by a later canonical edit leaves stale profile copies. Re-synchronize before the final comparison.
- A disabled-list hand-maintained from memory misses newly discovered bundled/local skills. Enumerate actual `SKILL.md` frontmatter names and compute the disabled set from inventory.
- A successful `config check` does not prove skills are scoped correctly; inspect the rendered effective skill list.
- An archive performed before the receipt and smoke test hides incomplete work. Keep the workspace at its original path until the verification gate passes.
