---
name: t3-code
description: "Drive coding agent threads on a local T3 Code server."
version: 1.0.0
author: hermes-orchestrator
license: MIT
platforms: [linux]
metadata:
  hermes:
    tags: [Coding-Agent, T3-Code, Thread-Management, Orchestration]
    related_skills: [claude-code, codex, t3code-connect-troubleshooting]
---

# T3 Code — Hermes Orchestration Guide

Drive coding tasks by starting threads on a local T3 Code server from Hermes.
T3 Code runs an agent server that manages Claude Code, Codex, or other coding
agents per-project with its own state, checkpoints, git worktrees, and session
persistence.

## When to use

- The user has a thread/task they want dispatched to a coding agent via T3 Code
- You need to start, monitor, and read back a coding thread
- The user wants to "watch" a T3 thread execute without doing the work yourself
- A sequence of tickets from a specification doc needs to be run, each in its own fresh thread, with questions relayed back to the user

## Prerequisites

- T3 Code server running on this host (systemd user service or foreground)
- Service check: `ss -lntp | grep 3773` — service should be listening
- CLI check: `npx t3 thread --help` shows subcommands (no auth/token needed for local CLI)
- Health check: `systemctl --user is-active t3code.service`

## Project Discovery

Not every registered project has a valid workspace folder on this host. Always
verify before starting a thread:

```
python3 -c "
import sqlite3, os
con = sqlite3.connect('file:/home/liam/.t3/userdata/state.sqlite?mode=ro', uri=True)
for pid, title, root in con.execute('SELECT project_id, title, workspace_root FROM projection_projects WHERE deleted_at IS NULL'):
    status = 'OK' if os.path.isdir(root) else 'MISSING'
    print(f'{title:30s} {status}  {root}')
"
```

A project whose workspace folder is MISSING will fail with `"This thread's
workspace folder no longer exists or is not a directory"`. Pick a project with
OK, or use the scratch project at `/home/liam/.t3/scratch` (registered as
`"No project"`) which always exists.

### Register a new project

When the repo is cloned to disk but not yet a t3 project:

```bash
npx t3 project add /home/liam/Projects/repo-name
```

Verify it appears in the workspace check above before starting threads.

## Starting a Thread

### One-shot with wait (PREFERRED)

```
terminal(command="npx t3 thread start /path/to/project 'Your task here' --wait")
```

Blocks until the agent finishes and returns the full reply on stdout. Exit
code: 0 = success, 1 = failure, 2 = waiting for user input. No polling, no
tmux, no capture-pane.

### Named thread

```
terminal(command="npx t3 thread start /path/to/project 'Task' --title 'fix/slug' --wait")
```

### Fire-and-forget (get thread ID, monitor later)

```
terminal(command="npx t3 thread start /path/to/project 'Task'")
# Returns: Thread mcp:<uuid>
```

## Reading Threads

### Latest messages

```
terminal(command="npx t3 thread show mcp:<thread-id> --messages 10")
```

### Full thread as JSON

```
terminal(command="npx t3 thread show mcp:<thread-id> --json")
```

### List threads in a project

```
terminal(command="npx t3 thread list --project /path/to/project")
```

## Sending Follow-ups

```
terminal(command="npx t3 thread send mcp:<thread-id> 'Follow-up instruction' --wait")
```

## Verifying the Service

```
ss -lntp | grep 3773   # server listening
curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:3773/mcp  # MCP endpoint (secondary)
npx t3 thread list --limit 2  # CLI reaches server
```

## The MCP Endpoint (secondary path)

T3 Code exposes an MCP endpoint at `http://127.0.0.1:3773/mcp`. The CLI
commands above are cleaner for Hermes orchestration. Use the MCP path only
when the CLI is unavailable or raw tool access is needed.

## Pitfalls

1. **Verify project workspace exists first** — the DB may reference deleted
   folders. Check `os.path.isdir()` before dispatching.
2. **Set a generous `timeout` on --wait** — agents can run minutes for
   multi-step tasks. Default 180s; raise to 600s for complex work.
3. **Project default model runs, no CLI override** — can be expensive.
   Scratch project for throwaway work.
4. **Local CLI needs no auth/token** — same host only.
5. **Agent has full-access mode** — can read/write/execute in the project
   directory. Treat threads as real agent sessions.
6. **Thread IDs include the `mcp:` prefix** — always include it in show/send
   commands (`mcp:<uuid>`).
7. **Stopped/failed threads are still readable** — use thread show or query
   `projection_thread_sessions` in the SQLite DB for last_error.
8. **Concurrent threads run in parallel** — independent sessions, separate
   worktrees.
9. **No mid-turn steering** — `send` queues a message for the agent's next
   turn; you cannot interrupt an in-progress response.
10. **A `--wait` exit code 2 means the agent is waiting for user input** —
    read the thread, ask the user, then send a follow-up.
11. **GitHub account mismatch blocks worktree provisioning and PR creation** —
    all t3 git operations (worktree fetch, PR push, issue creation)
    authenticate through the active `gh` account via the credential helper.
    If the active account is not the repo owner, worktree provisioning fails
    with `Git could not authenticate`, and PR/issue operations fail or route
    to the wrong org. Verify with `gh auth status` and switch to the owner
    account with `gh auth switch -u <owner>` before starting any thread.
12. **Concurrent threads merging sequentially cause conflicts** — each thread
    branches from the same main commit. When thread A merges, main moves
    forward but thread B's branch stays on the old base. After every PR merge,
    rebase all remaining open branches onto origin/main before merging the
    next. See the `github` skill's `references/rebase-open-branches.md` for
    the full workflow.

## Structured Ticket Run (Babysitting Mode)

Run a prescribed sequence of tickets/coding tasks from a specification doc,
each in its own fresh thread, with questions relayed back to the user.

### Dry-run / capability probe

Before committing to a multi-ticket run, the user may ask you to verify the
mechanics first. Run a single harmless ping thread in a scratch project to
validate the pipe works end-to-end. No ticket content enters the thread during
the dry run.

### Protocol

1. **Clone or verify the project exists on disk** — repo must be local before
   `npx t3 project add` or thread-start works.
2. **Register the project** — `npx t3 project add /path/to/repo` if not already
   registered (check with the Project Discovery SQLite query above).
3. **Pre-flight repo setup** (before any threads):
   a. **GitHub credentials**: switch to the repo owner's account so issue
      filing and PR creation use the right identity:
      ```bash
      gh auth switch -u <repo-owner>
      gh auth status 2>&1 | grep -E 'Logged in|Active account'
      ```
   b. **AGENTS.md rules block**: the spec doc may place coding instructions
      in the repo's `AGENTS.md` so individual prompts stay short
      (`/implement #N`). If `AGENTS.md` exists but lacks the rules block,
      add it from the spec doc. If it does not exist, prompts carry the full
      ticket text.
   c. **Resolve ticket source**: tickets reference either GitHub issues
      (`/implement #N`) or inline text from the spec doc. When only inline
      text exists, file the issues first from the spec doc's ticket body:
      ```
      gh issue create --title "T5: <title>" --body "$(cat <<'EOF'
      <full ticket text>
      EOF
      )"
      ```
      File all needed issues before starting any thread. This keeps prompts
      clean for `/implement #N` — especially important for long ticket
      sequences. When the user has already run earlier tickets without
      issues (e.g. T1 and T2 done, no issues for them), use the NEXT
      available issue number for new tickets.
4. **Start threads in the user's specified order**, not numeric/issue-number
   order. The user says "T4, T5, T11, T12, then T3" — follow that sequence
   exactly.
5. **Each ticket gets its own fresh thread** — one per ticket, never reuse or
   continue an old thread. This is the /clear-between-prompts equivalent.
6. **Fire the ticket prompt into its own thread**, using either:
   - `/implement #N` (if issues were filed) — keeps prompts short
   - `/implement T4: <full spec text>` (if filing issues was skipped) —
     carry the full task body from the spec doc
   - `--wait` for short tasks (exit code 2 = waiting for user input)
   - Fire-and-forget + periodic poll for longer tasks
7. **Babysit**: watch each thread start → run → finish or hit a question.
   When the t3 agent asks a question (exit code 2, or output contains
   `[QUESTION:` / explicit user-question markers), **relay the question
   verbatim** to the user — never answer autonomously. Wait for the user's
   answer, then send it as a follow-up via `npx t3 thread send`.
8. **Compact status updates** during the run: thread started, thread state,
   question relayed (with quotation), user answered, thread complete. No
   narrative commentary, no filler — the user is watching the process and
   wants status signals, not storytelling.

### Reporting

After each ticket finishes, report:
- Which ticket ran
- Outcome (success / partial / blocked / failed)
- Any question the agent asked and the user's answer
- What was delivered (branch, PR, file)
- One sentence next-ticket plan

After the full sequence, summarize: what ran, what was accepted, what remains.

## Strict-Follower Mode for Inherited Threads

When the user hands you a T3 Code chat/thread and says "watch it, do what it
says":

1. Verify the thread exists and is readable: `npx t3 thread show <id> --messages 5`
2. Follow instructions in that chat literally — the chat is the spec, no
   improvisation, no context from other conversations
3. Relay any question the thread-agent asks verbatim to the user; do not answer
   autonomously
4. Apply the same compact-status style as the Structured Ticket Run above

## User-input detection

When `--wait` returns exit code 2, the agent is blocked on user input. Read
the thread to find the question:

```bash
npx t3 thread show mcp:<thread-id> --messages 5
```

Copy the question verbatim to the user. Do not paraphrase. Do not answer it.
Wait for the user's response, then:

```bash
npx t3 thread send mcp:<thread-id> 'User provided answer verbatim' --wait
```

## Related

- `t3code-connect-troubleshooting` (devops) — service offline, relay 502, repair
- `claude-code` (autonomous-ai-agents) — direct Claude Code CLI
- `codex` (autonomous-ai-agents) — direct Codex CLI
