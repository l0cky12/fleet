# Scoped Git Change Evidence Receipt

Use this receipt after a local commit or a remote push. Report only facts verified during the task.

```markdown
## Scope
- Repository: `<path or owner/repo>`
- Approved artifact(s): `<exact paths>`
- Authorization used: `<edit | commit | push | PR | merge>`

## Local Change
- Branch: `<branch>`
- Baseline inspected: `<local ref and SHA>`
- Commit: `<SHA>` — `<subject>`
- Changed paths: `<exact list>`
- Checks: `<commands/checks and results>`

## Remote Delivery
- Remote: `<remote>`
- Pushed branch: `<branch>`
- Remote ref verification: `<remote ref> = <SHA>`
- Force push: `no`
- PR created: `<no | URL>`
- Default branch changed: `no`

## Preserved Work
- Unrelated local changes intentionally not staged or committed:
  - `<path(s)>`

## Safety
- Credentials, tokens, and real user data included: `no`
- Live operational actions performed: `<no | exact authorized action>`
```

## Minimum checks

- Verify exact paths in the commit, not only `git status`.
- Verify the intended remote ref points to the approved SHA after push.
- When the working tree began dirty, state which unrelated paths were deliberately excluded.
- If a remote fetch was not done, describe the baseline as a **local** remote-tracking ref; do not claim the branch was current upstream.
