# Implement or refactor

Trace the user action to its effect. Check the active branch, local edits and existing patterns. For shared interfaces, check downstream callers before changing the contract. Deliver one working path at a time. Test the requested behavior and a nearby regression against the changed version. Keep unrelated cleanup out. Building, publishing and rolling out are separate actions.

Choose the data model before writing logic. Refactors first pin behavior with a characterization test, snapshot or equivalence harness, since type checks and lint are not a pin. Subtract dead weight before adding. Migrate every caller and delete the old API in the same wave with no shim, then search strings and docs for missed usages. Revert a change that does not reduce reader load. Use small ordered commits and give each file-writing helper its own worktree.
