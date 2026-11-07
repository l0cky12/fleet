# Private repo read path for research subagents

## Problem

A research subagent (delegate_task, kanban worker, coding-agent CLI) dispatched
to inspect a private GitHub repo will fail because the subagent sandbox inherits
none of the parent's SSH credentials, gh CLI auth, or cached tokens:

- `api.github.com/repos/<user>/<repo>` returns 404 (private repos are
authentication-gated on the unauthenticated endpoint)
- `git clone https://github.com/<user>/<repo>.git` fails with "could not read Username"
  (no cred helpers in the sandbox)
- `api.github.com/users/<user>/repos` lists only public repos by name — no
  content is accessible from private repos

## Fix: provide a local checkout path

The parent's shell (the orchestrator's terminal) has SSH key access. Subagents
have filesystem access to paths but not the SSH credentials to reach GitHub
directly. In the delegation contract's `context` field, include the absolute path
of an existing local checkout of the repo, and tell the subagent to use
`read_file`, `search_files`, and `git log --oneline -5` on that path instead of
fetching from GitHub.

## Pre-dispatch verification

Before writing the contract, confirm:
- The checkout exists: `ls <path>`
- It is the right branch: `cd <path> && git rev-parse --abbrev-ref HEAD`
- It can be read from: `cd <path> && git log --oneline -1`

If no checkout exists locally, create a shallow clone into TMPDIR first:

```
cd /home/hermeswebui/.hermes/cache/scratch && \\
git clone --depth 1 git@github.com:<user>/<repo>.git <target-dir>
```

Then pass the absolute path in the contract.

## Pitfalls

### Late steer misses a fast-finishing subagent

If you discover the blocker mid-flight by tailing the live transcript and issue
a `delegate_task(action='steer')` with the local path, the steer is consumed
only if the subagent has an active tool call still executing. If the child
finishes its last tool call before the steer arrives, the steer is reported as
`missed_steer` — the child never received it. Kill-and-re-dispatch is faster
than waiting for a missed steer.

Prevention: include the local path in the initial contract rather than relying
on steer.

### web_extract cannot reach GitHub URLs

On this Hermes installation, `web_extract` returns "search-only backend" for
any GitHub URL because the backend (OpenAI Codex Responses) cannot fetch URLs.
The local clone path bypasses both the auth wall and the extraction backend
limit in one step. Prefer the local path over trying web_extract on a GitHub URL.

## Scope

This pattern applies to any subagent medium (delegate_task, kanban worker,
coding-agent CLI) that needs read access to a private GitHub repository. The
parent shell (the orchestrator's terminal) has SSH keys and gh auth configured
at `/home/hermeswebui/.ssh/`; subagents run with a clean shell profile.
