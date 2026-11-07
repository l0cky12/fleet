# NOMMA-IT-APP Branch Conventions

Repo: `/home/liam/Projects/nomma-it-app`

| Branch | Purpose | Notes |
|--------|---------|-------|
| `master` | Production / deploy target. Pushed to `origin` (`github-work`). Used by the Ansible playbook and the push-etiquette flow. | `git rev-parse HEAD` written to `.deployed-revision` on deploy. |
| `Dev` | Active development branch. Where changes land before merging to master. **Capital D** — case-sensitive on Linux. Used by the morning-brief cron prompt for dev inspection. | `git log Dev --oneline -10` works; `git log dev --oneline` returns empty. |
| `test/vista-redesign` | Visual redesign worktree branch (Forge profile). |
| `test/forge-optimize` | Backend optimization worktree branch (Vista profile). |

## Morning-brief usage

The cron prompt reads the Dev branch (read-only) to propose 3 improvement ideas each day. The branch name is literal — `Dev` with capital D — so the git command in the prompt must match exactly.

## Case-sensitivity rule
On Linux, `git log Dev` and `git log dev` are different branches. Before using a branch name in any cron prompt, script, or git command, verify the exact spelling via `git branch --list` or `git branch --all` from the repo root. The repo checkout's `git rev-parse --abbrev-ref HEAD` tells you the currently checked-out branch.
