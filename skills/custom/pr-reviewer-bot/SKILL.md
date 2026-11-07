---
name: pr-reviewer-bot
description: "Use when operating the codex-reviewer PR auto-review bot."
version: 1.0.0
tags: [github, pr, review, automation, codex, cron]
---

# PR Reviewer Bot (codex-reviewer)

Live since 2026-11-04. Reviews NEW PRs only on repos owned by fhlkfds and
l0cky12; PRs opened before go-live are seeded in state and never commented on.

## Components
- Profile: `/home/liam/.hermes/profiles/codex-reviewer/` (SOUL.md = reviewer
  persona; model z-ai/glm-5.3-flash via openrouter, for chat surface only)
- Watcher: `/home/liam/.hermes/profiles/codex-reviewer/bin/watch-prs.sh`
  (system cron `* * * * *`, flock single-instance, logs to `watch.log`)
- State: `state.json` maps `repo#N` -> last-reviewed head SHA; a new push to an
  open PR triggers re-review
- Brain: `codex exec -s read-only --output-last-message` (ChatGPT auth at
  ~/.codex); persona read from SOUL.md, embedded fallback if missing
- Posting: `gh pr comment` only (as l0cky12). NEVER approve/request-changes,
  merge, or push.

## Ops
- Disable: remove the `# codex-reviewer PR watcher` block from crontab.
- Enable: re-add `* * * * * /home/liam/.hermes/profiles/codex-reviewer/bin/watch-prs.sh >> .../watch.log 2>&1`.
- Reset a PR for re-review: delete its key from state.json.
- Re-seed: rename state.json; next tick marks ALL open PRs as seen (no backlog spam).
- Known transient: codex 429 on model refresh -> tick retries, no bad state.
- Watch out: `codex exec` treats a prompt starting with `---` as a CLI flag;
  prompt must start with a plain header line.

## Planned hardening
- Swap to a fine-grained GitHub PAT (contents:read + pull-requests:write only)
  instead of the full-scope l0cky12 token.
- Optional webhook mode for seconds-level latency (needs public HTTPS endpoint
  + signature verification); 1-minute poll chosen as sufficient.

## Related
- t3-code (builder threads), github (gh CLI), github-issue-to-pr (builder loop)